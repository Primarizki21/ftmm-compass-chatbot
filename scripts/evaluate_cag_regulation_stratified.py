#!/usr/bin/env python3
"""
Evaluasi CAG vs RAG pada 80 QA regulasi/SOP dengan korpus identik.

CAG memuat seluruh 262 chunk regulasi ke system prompt; RAG mengambil top-k
dari indeks FAISS regulasi yang sama. Keduanya memakai instruksi sistem identik
dan generator hosted yang sama sehingga perbedaan hanya pada cara context
dikirim ke model.
"""

import argparse
import csv
import hashlib
import json
import logging
import os
import random
import re
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = Path(__file__).resolve().parent
for p in (PROJECT_ROOT, SCRIPT_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from src.engine.base import LLMClientAdapter, clean_thinking_content, get_ollama_client
from src.engine.decider import System1Decider
from src.engine.pure_cag import PureCAGEngine
from src.engine.pure_rag import PureRAGEngine
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate
from src.knowledge.regulation_retriever import get_regulation_retriever
from evaluate_holistic_gt_master import (
    compute_cosine_similarity,
    compute_fact_recall,
    get_gpu_vram_mib,
    get_wsl2_swap_stats,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("eval_cag_regulation")
logging.getLogger("httpx").setLevel(logging.WARNING)

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "docs" / "exp-041_cag_regulation_stratified"
DEFAULT_MODEL = os.getenv("LLM_MODEL_NAME", "deepseek-v4.1-flash")
DEFAULT_EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")

REGULATION_INSTRUCTION = """Anda adalah **Compass AI**, asisten penasihat akademik FTMM Universitas Airlangga.
Jawab pertanyaan mahasiswa secara langsung, padat, dan akurat berdasarkan ketentuan resmi yang diberikan.
Jangan berhalusinasi. Bedakan batas beban SKS semester dari syarat SKS kumulatif kegiatan seperti PKL, proposal skripsi, dan yudisium."""

REGULATION_RAG_TEMPLATE = (
    REGULATION_INSTRUCTION
    + "\n\n[KONTEKS REGULASI HASIL RETRIEVAL]:\n{context}"
)

REGULATION_CAG_HEADER = "\n\n[KORPUS REGULASI LENGKAP]:\n"

PRICE_INPUT_MISS_PER_M = float(os.getenv("OPENCODE_PRICE_INPUT_MISS_PER_M", "0.15"))
PRICE_INPUT_HIT_PER_M = float(os.getenv("OPENCODE_PRICE_INPUT_HIT_PER_M", "0.003"))
PRICE_OUTPUT_PER_M = float(os.getenv("OPENCODE_PRICE_OUTPUT_PER_M", "0.60"))


def _as_int(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def normalize_usage(usage: dict[str, Any] | None) -> dict[str, int]:
    usage = usage or {}
    prompt = _as_int(usage.get("prompt_tokens"))
    completion = _as_int(usage.get("completion_tokens"))
    details = usage.get("prompt_tokens_details") or {}
    cache_hit = _as_int(
        usage.get("prompt_cache_hit_tokens")
        or details.get("cached_tokens")
        or usage.get("cache_read_input_tokens")
    )
    cache_miss = _as_int(usage.get("prompt_cache_miss_tokens"))
    if cache_miss == 0 and prompt:
        cache_miss = max(prompt - cache_hit, 0)
    return {
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "cache_hit_tokens": min(cache_hit, prompt) if prompt else cache_hit,
        "cache_miss_tokens": cache_miss,
    }


def build_cag_prompt(chunks: list[str]) -> str:
    return REGULATION_INSTRUCTION + REGULATION_CAG_HEADER + "\n\n".join(chunks)


def expected_regulation_ids(item: dict[str, Any], valid_ids: set[str]) -> list[str]:
    source_ids = re.findall(r"\d+", str(item.get("source_id", "")))
    prefixes = ("akademik", "sop", "skripsi", "pkl", "yudisium")
    candidates = {f"{prefix}_{sid}" for sid in source_ids for prefix in prefixes}
    return sorted(candidates & valid_ids)


def regulation_ir_metrics(
    hits: list[dict[str, Any]], expected_ids: list[str]
) -> dict[str, float]:
    retrieved = [str(h.get("regulation", {}).get("id", "")) for h in hits]
    expected = set(expected_ids)
    first_rank = 0
    for rank, chunk_id in enumerate(retrieved, start=1):
        if chunk_id in expected:
            first_rank = rank
            break
    matched = expected & set(retrieved[:3])
    return {
        "hit@1": 1.0 if retrieved[:1] and retrieved[0] in expected else 0.0,
        "hit@3": 1.0 if matched else 0.0,
        "hit@5": 1.0 if expected & set(retrieved[:5]) else 0.0,
        "recall@3": (len(matched) / len(expected)) if expected else 0.0,
        "mrr": (1.0 / first_rank) if first_rank else 0.0,
    }


def select_items(
    items: list[dict[str, Any]],
    source_types: list[str],
    sample_per_type: int,
    seed: int,
    limit: int | None,
) -> list[dict[str, Any]]:
    selected = items
    if source_types:
        wanted = {s.lower() for s in source_types}
        selected = [
            item
            for item in selected
            if str(item.get("source_type", "")).lower() in wanted
        ]

    if sample_per_type > 0:
        rng = random.Random(seed)
        buckets: dict[str, list[dict[str, Any]]] = {}
        for item in selected:
            buckets.setdefault(str(item.get("source_type", "")), []).append(item)
        sampled: list[dict[str, Any]] = []
        for source_type in sorted(buckets):
            bucket = buckets[source_type]
            sampled.extend(rng.sample(bucket, min(sample_per_type, len(bucket))))
        selected = sampled

    if limit:
        selected = selected[:limit]
    return selected


def _mean(values: list[float]) -> float:
    return float(np.mean(values)) if values else 0.0


def _p50(values: list[float]) -> float:
    return float(np.median(values)) if values else 0.0


def _p95(values: list[float]) -> float:
    return float(np.percentile(values, 95)) if values else 0.0


def _cost_usd(usage: dict[str, int]) -> float:
    miss = max(usage["prompt_tokens"] - usage["cache_hit_tokens"], 0)
    return (
        miss / 1_000_000 * PRICE_INPUT_MISS_PER_M
        + usage["cache_hit_tokens"] / 1_000_000 * PRICE_INPUT_HIT_PER_M
        + usage["completion_tokens"] / 1_000_000 * PRICE_OUTPUT_PER_M
    )


def _embed(text: str, embed_model: str) -> np.ndarray:
    resp = get_ollama_client().embed(model=embed_model, input=text, keep_alive=-1)
    vec = np.array(resp["embeddings"][0], dtype=np.float32)
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def aggregate_arm(records: list[dict[str, Any]], arm: str) -> dict[str, Any]:
    rows = [r["architectures"][arm] for r in records if arm in r.get("architectures", {})]
    usages = [row["usage"] for row in rows]
    total_prompt = sum(u["prompt_tokens"] for u in usages)
    total_hit = sum(u["cache_hit_tokens"] for u in usages)
    total_completion = sum(u["completion_tokens"] for u in usages)
    warm_rows = rows[1:] if len(rows) > 1 else []
    warm_prompt = sum(row["usage"]["prompt_tokens"] for row in warm_rows)
    warm_hit = sum(row["usage"]["cache_hit_tokens"] for row in warm_rows)
    return {
        "queries": len(rows),
        "mean_fact_recall": _mean([row["fact_recall"] for row in rows]),
        "mean_semantic_sim": _mean([row["semantic_sim"] for row in rows]),
        "mean_total_latency_ms": _mean([row["total_latency_ms"] for row in rows]),
        "p50_total_latency_ms": _p50([row["total_latency_ms"] for row in rows]),
        "p95_total_latency_ms": _p95([row["total_latency_ms"] for row in rows]),
        "mean_generation_latency_ms": _mean([row["generation_latency_ms"] for row in rows]),
        "mean_retrieval_latency_ms": _mean([row["retrieval_latency_ms"] for row in rows]),
        "mean_prompt_tokens": _mean([u["prompt_tokens"] for u in usages]),
        "mean_completion_tokens": _mean([u["completion_tokens"] for u in usages]),
        "total_prompt_tokens": total_prompt,
        "total_completion_tokens": total_completion,
        "cache_hit_tokens": total_hit,
        "cache_hit_rate": (total_hit / total_prompt) if total_prompt else 0.0,
        "cold_prompt_tokens": usages[0]["prompt_tokens"] if usages else 0,
        "warm_p50_latency_ms": _p50([row["total_latency_ms"] for row in warm_rows]),
        "warm_cache_hit_rate": (warm_hit / warm_prompt) if warm_prompt else 0.0,
        "total_cost_usd_estimate": sum(_cost_usd(u) for u in usages),
    }


def write_metrics_csv(path: Path, summary: dict[str, dict[str, Any]]) -> None:
    fields = [
        "architecture", "queries", "fact_recall_pct", "semantic_similarity",
        "p50_latency_ms", "p95_latency_ms", "mean_prompt_tokens",
        "mean_completion_tokens", "total_prompt_tokens", "total_completion_tokens",
        "cache_hit_tokens", "cache_hit_rate_pct", "warm_cache_hit_rate_pct",
        "warm_p50_latency_ms", "total_cost_usd_estimate",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for arm, m in summary.items():
            writer.writerow({
                "architecture": arm,
                "queries": m["queries"],
                "fact_recall_pct": round(m["mean_fact_recall"] * 100, 2),
                "semantic_similarity": round(m["mean_semantic_sim"], 4),
                "p50_latency_ms": round(m["p50_total_latency_ms"], 2),
                "p95_latency_ms": round(m["p95_total_latency_ms"], 2),
                "mean_prompt_tokens": round(m["mean_prompt_tokens"], 1),
                "mean_completion_tokens": round(m["mean_completion_tokens"], 1),
                "total_prompt_tokens": m["total_prompt_tokens"],
                "total_completion_tokens": m["total_completion_tokens"],
                "cache_hit_tokens": m["cache_hit_tokens"],
                "cache_hit_rate_pct": round(m["cache_hit_rate"] * 100, 2),
                "warm_cache_hit_rate_pct": round(m["warm_cache_hit_rate"] * 100, 2),
                "warm_p50_latency_ms": round(m["warm_p50_latency_ms"], 2),
                "total_cost_usd_estimate": round(m["total_cost_usd_estimate"], 6),
            })


def write_summary_markdown(
    path: Path,
    config: dict[str, Any],
    summary: dict[str, dict[str, Any]],
    regulation_ir: dict[str, float],
    routing: dict[str, float],
    hardware: dict[str, float],
) -> None:
    lines = [
        "# Evaluasi Stratified CAG vs RAG pada Regulasi FTMM\n",
        f"- **Tanggal:** {time.strftime('%Y-%m-%d')}",
        f"- **Dataset:** `{config['gt_dataset']}`; {config['queries']} QA "
        f"({config['category_counts']})",
        f"- **Korpus:** {config['corpus_chunks']} chunk regulasi; hash `{config['corpus_sha256'][:16]}`",
        f"- **Generator:** `{config['model']}` via `{config['backend']}`",
        f"- **Embedding:** `{config['embed_model']}`",
        f"- **Sesi CAG:** `{config['session_cag']}`",
        f"- **Sesi RAG:** `{config['session_rag']}`\n",
        "---\n",
        "## 1. Hasil Arsitektur\n",
        "| Arsitektur | Fact Recall | Semantic Sim | P50 | P95 | Prompt Tokens | Cache Hit | Warm Cache | Biaya Est. |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, m in summary.items():
        lines.append(
            f"| **{arm}** | {m['mean_fact_recall']*100:.2f}% | {m['mean_semantic_sim']:.4f} | "
            f"{m['p50_total_latency_ms']:.1f} ms | {m['p95_total_latency_ms']:.1f} ms | "
            f"{m['mean_prompt_tokens']:.1f} | {m['cache_hit_rate']*100:.1f}% | "
            f"{m['warm_cache_hit_rate']*100:.1f}% | ${m['total_cost_usd_estimate']:.4f} |"
        )

    lines.extend([
        "\n---\n",
        "## 2. Cache Analysis\n",
        f"- Query pertama CAG: `{summary.get('Pure CAG', {}).get('cold_prompt_tokens', 0)}` prompt token (cold).",
        f"- Cache hit CAG keseluruhan: `{summary.get('Pure CAG', {}).get('cache_hit_rate', 0)*100:.1f}%`.",
        f"- Cache hit CAG warm (query 2–N): `{summary.get('Pure CAG', {}).get('warm_cache_hit_rate', 0)*100:.1f}%`.",
        "- Klaim cache hanya berlaku jika `cache_hit_tokens` tersedia eksplisit dari usage API.",
        "\n---\n",
        "## 3. Regulation Retrieval (RAG)\n",
        f"- Hit@1: **{regulation_ir['hit@1']*100:.1f}%**",
        f"- Hit@3: **{regulation_ir['hit@3']*100:.1f}%**",
        f"- Recall@3: **{regulation_ir['recall@3']*100:.1f}%**",
        f"- MRR: **{regulation_ir['mrr']:.4f}**",
        "\n---\n",
        "## 4. Routing dan Hardware\n",
        f"- Tier 2 FRR: **{routing['frr_pct']:.2f}%**",
        f"- Routing accuracy (REGULATION_SOP): **{routing['routing_acc_pct']:.2f}%**",
        f"- Routing P50: **{routing['routing_p50_ms']:.2f} ms**",
        f"- Peak VRAM: **{hardware['peak_vram_mib']:.1f} MiB**",
        f"- WSL2 swap used: **{hardware['swap_used_mib']:.1f} MiB**",
        "\n---\n",
        "## 5. Catatan Metodologis\n",
        "- CAG dan RAG memakai instruksi sistem identik; perbedaan hanya pada context yang dikirim.",
        "- RAG memakai 262 chunk yang sama dengan CAG, bukan indeks silabus.",
        "- Generator hosted adalah renderer tetap; kualitas generasi bukan klaim utama.",
        "- Cache hit rate dihitung dari `usage` mentah; jika field cache tidak diekspos, angka 0% berarti tidak terukur, bukan miss.",
    ])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_readme(path: Path, config: dict[str, Any], summary: dict[str, dict[str, Any]]) -> None:
    lines = [
        "# Exp-041: Stratified CAG vs RAG pada Regulasi FTMM\n",
        "## Tujuan",
        "Mengukur apakah CAG penuh (262 chunk regulasi di system prompt) mengungguli RAG top-k "
        "pada korpus yang sama, serta apakah prompt caching benar-benar terjadi pada generator hosted.\n",
        "## Konfigurasi",
        f"- Dataset: `{config['gt_dataset']}` ({config['queries']} QA: {config['category_counts']})",
        f"- Korpus: {config['corpus_chunks']} chunk; hash `{config['corpus_sha256']}`",
        f"- Generator: `{config['model']}`; embedding: `{config['embed_model']}`",
        f"- Sesi CAG/RAG: `{config['session_cag']}` / `{config['session_rag']}`",
        "- CAG: 0 ms retrieval; RAG: FAISS top-3 dari korpus yang sama.\n",
        "## Hasil Ringkas",
        "| Arsitektur | Fact Recall | P50 | Cache Hit | Warm Cache |",
        "|---|---:|---:|---:|---:|",
    ]
    for arm, m in summary.items():
        lines.append(
            f"| **{arm}** | {m['mean_fact_recall']*100:.2f}% | "
            f"{m['p50_total_latency_ms']:.1f} ms | {m['cache_hit_rate']*100:.1f}% | "
            f"{m['warm_cache_hit_rate']*100:.1f}% |"
        )
    lines.extend([
        "\n## Artefak",
        "- `benchmark_summary.md`",
        "- `benchmark_metrics.csv`",
        "- `benchmark_results.json`",
        "- `benchmark_raw_traces.jsonl`",
        "- `scripts/evaluate_cag_regulation_stratified.py`",
        "- `tests/test_cag_regulation_stratified.py`",
    ])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _is_rate_limit(exc: Exception) -> bool:
    text = str(exc).lower()
    return "429" in text or "rate limit" in text or "rate_limit" in text


def generate_with_retry(
    engine: Any,
    question: str,
    max_retries: int,
    retry_delay: float,
) -> Any:
    for attempt in range(max_retries + 1):
        try:
            return engine.generate_answer(question)
        except Exception as exc:
            if not _is_rate_limit(exc) or attempt >= max_retries:
                raise
            wait = min(retry_delay * (2 ** attempt), 300.0)
            logger.warning("Rate limit; retry %d/%d in %.0fs", attempt + 1, max_retries, wait)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gt-dataset", type=str, default=str(DEFAULT_GT_PATH))
    parser.add_argument("--output-dir", type=str, default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--embed-model", type=str, default=DEFAULT_EMBED_MODEL)
    parser.add_argument("--source-types", type=str, default="Regulasi Akademik,SOP Layanan")
    parser.add_argument("--sample-per-type", type=int, default=0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--session-prefix", type=str, default=time.strftime("cag-reg-%Y%m%d"))
    parser.add_argument("--request-interval", type=float, default=15.0)
    parser.add_argument("--max-retries", type=int, default=6)
    parser.add_argument("--retry-delay", type=float, default=25.0)
    parser.add_argument("--arms", type=str, default="CAG,RAG")
    args = parser.parse_args()

    arm_map = {"CAG": "Pure CAG", "RAG": "Pure RAG"}
    selected_arms = [arm_map[a.strip()] for a in args.arms.split(",") if a.strip() in arm_map]
    if not selected_arms:
        raise SystemExit("--arms harus berisi CAG dan/atau RAG.")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = output_dir / "_checkpoint.jsonl"
    completed: dict[tuple[str, str], dict[str, Any]] = {}
    if checkpoint_path.exists():
        for line in checkpoint_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            completed[(str(item["arm"]), str(item["record_id"]))] = item["data"]
        logger.info("Loaded %d completed arm results from checkpoint", len(completed))

    gt_path = Path(args.gt_dataset)
    items = json.loads(gt_path.read_text(encoding="utf-8"))
    source_types = [s.strip() for s in args.source_types.split(",") if s.strip()]
    selected = select_items(items, source_types, args.sample_per_type, args.seed, args.limit)
    if not selected:
        raise SystemExit("Tidak ada item yang cocok dengan filter source-types.")
    category_counts: dict[str, int] = {}
    for item in selected:
        key = str(item.get("source_type", ""))
        category_counts[key] = category_counts.get(key, 0) + 1
    logger.info("Selected %d QA: %s", len(selected), category_counts)

    embed_model = args.embed_model
    tier2 = Tier2SemanticGate(embed_model=embed_model)
    tier2.initialize()
    decider = System1Decider(embed_model=embed_model)
    decider.initialize()
    reg_retriever = get_regulation_retriever()
    regulations, chunks = reg_retriever.get_corpus()
    corpus_topics = {"skripsi", "pkl", "yudisium", "akademik", "sop"}
    paired = [
        (r, c)
        for r, c in zip(regulations, chunks)
        if r.get("topic") in corpus_topics and not str(r.get("source_name", "")).startswith("http")
    ]
    regulations, chunks = [p[0] for p in paired], [p[1] for p in paired]
    valid_ids = {str(r.get("id", "")) for r in regulations}
    cag_prompt = build_cag_prompt(chunks)
    corpus_sha = hashlib.sha256(cag_prompt.encode("utf-8")).hexdigest()

    session_cag = f"{args.session_prefix}-cag"
    session_rag = f"{args.session_prefix}-rag"
    cag_engine = PureCAGEngine(
        model=args.model,
        llm_client=LLMClientAdapter(opencode_session_id=session_cag),
        system_prompt=cag_prompt,
    )
    rag_engine = PureRAGEngine(
        model=args.model,
        top_k=args.top_k,
        llm_client=LLMClientAdapter(opencode_session_id=session_rag),
        retriever=reg_retriever,
        retriever_kind="regulation",
        system_prompt_template=REGULATION_RAG_TEMPLATE,
    )

    records: list[dict[str, Any]] = []
    gt_vectors: dict[str, np.ndarray] = {}
    routing_correct = 0
    frr_count = 0
    routing_latencies: list[float] = []
    regulation_ir_rows: list[dict[str, float]] = []

    for idx, item in enumerate(selected, start=1):
        question = str(item.get("question", "")).strip()
        gt_answer = str(item.get("answer", "")).strip()
        t0 = time.perf_counter()
        q_vec = _embed(question, embed_model)
        gt_vec = _embed(gt_answer, embed_model)
        tier2_res = tier2.check(question, query_vec=q_vec)
        dec_res = decider.decide(question, query_vec=q_vec)
        routing_latencies.append(dec_res.latency_ms)
        if tier2_res.is_ood:
            frr_count += 1
        if str(dec_res.category.value) == "REGULATION_SOP":
            routing_correct += 1
        reg_hits = reg_retriever.retrieve(question, top_k=max(args.top_k, 5), query_vec=q_vec)
        expected_ids = expected_regulation_ids(item, valid_ids)
        ir = regulation_ir_metrics(reg_hits, expected_ids)
        if expected_ids:
            regulation_ir_rows.append(ir)
        record_id = str(item.get("id", idx))
        gt_vectors[record_id] = gt_vec
        records.append({
            "id": record_id,
            "question": question,
            "answer": gt_answer,
            "source_id": str(item.get("source_id", "")),
            "source_type": str(item.get("source_type", "")),
            "expected_chunk_ids": expected_ids,
            "decider_route": dec_res.category.value,
            "decider_latency_ms": dec_res.latency_ms,
            "tier2_blocked": tier2_res.is_ood,
            "shared_embed_ms": (time.perf_counter() - t0) * 1000.0,
            "regulation_ir": ir,
            "architectures": {},
        })
        for arm in ("Pure CAG", "Pure RAG"):
            cached = completed.get((arm, record_id))
            if cached is not None:
                records[-1]["architectures"][arm] = cached
        print(f"\rEmbedding/routing {idx}/{len(selected)}", end="", flush=True)
    print()

    arm_specs = [("Pure CAG", cag_engine), ("Pure RAG", rag_engine)]
    for arm, engine in arm_specs:
        if arm not in selected_arms:
            continue
        last_request_at = 0.0
        for idx, record in enumerate(records, start=1):
            if arm in record["architectures"]:
                continue
            elapsed = time.monotonic() - last_request_at
            if last_request_at and elapsed < args.request_interval:
                time.sleep(args.request_interval - elapsed)
            try:
                res = generate_with_retry(
                    engine,
                    record["question"],
                    max_retries=args.max_retries,
                    retry_delay=args.retry_delay,
                )
            except Exception as exc:
                logger.error("%s gagal pada Q %s: %s", arm, record["id"], exc)
                raise
            last_request_at = time.monotonic()
            answer = clean_thinking_content(res.answer)
            usage = normalize_usage((res.metadata or {}).get("usage", {}))
            ans_vec = _embed(answer, embed_model)
            fact_recall = compute_fact_recall(
                answer, record["answer"], source_id=record["source_id"]
            )
            semantic = compute_cosine_similarity(
                gt_vectors[record["id"]], ans_vec
            )
            data = {
                "answer": answer,
                "fact_recall": fact_recall,
                "semantic_sim": semantic,
                "total_latency_ms": res.total_latency_ms,
                "generation_latency_ms": res.generation_latency_ms,
                "retrieval_latency_ms": res.retrieval_latency_ms,
                "tokens_generated": res.tokens_generated,
                "usage": usage,
            }
            record["architectures"][arm] = data
            with open(checkpoint_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(
                    {"arm": arm, "record_id": record["id"], "data": data},
                    ensure_ascii=False,
                ) + "\n")
                f.flush()
                os.fsync(f.fileno())
            print(f"\r{arm} {idx}/{len(records)}", end="", flush=True)
        print()

    traces_path = output_dir / "benchmark_raw_traces.jsonl"
    with open(traces_path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    summary = {
        arm: aggregate_arm(records, arm)
        for arm in ("Pure CAG", "Pure RAG")
        if any(arm in r["architectures"] for r in records)
    }
    regulation_ir = {
        key: _mean([row[key] for row in regulation_ir_rows])
        for key in ("hit@1", "hit@3", "hit@5", "recall@3", "mrr")
    }
    routing = {
        "frr_pct": (frr_count / len(records) * 100) if records else 0.0,
        "routing_acc_pct": (routing_correct / len(records) * 100) if records else 0.0,
        "routing_p50_ms": _p50(routing_latencies),
    }
    hardware = {
        "peak_vram_mib": get_gpu_vram_mib(),
        "swap_used_mib": get_wsl2_swap_stats()["swap_used_mib"],
    }
    config = {
        "gt_dataset": str(gt_path),
        "queries": len(records),
        "category_counts": category_counts,
        "corpus_chunks": len(chunks),
        "corpus_sha256": corpus_sha,
        "model": args.model,
        "embed_model": embed_model,
        "backend": os.getenv("LLM_BACKEND", "unknown"),
        "session_cag": session_cag,
        "session_rag": session_rag,
        "top_k": args.top_k,
        "seed": args.seed,
        "source_types": source_types,
    }
    results = {
        "config": config,
        "architecture_comparison": summary,
        "regulation_retrieval": regulation_ir,
        "routing": routing,
        "hardware_invariants": hardware,
        "pricing_estimate": {
            "input_miss_per_m": PRICE_INPUT_MISS_PER_M,
            "input_hit_per_m": PRICE_INPUT_HIT_PER_M,
            "output_per_m": PRICE_OUTPUT_PER_M,
        },
    }
    (output_dir / "benchmark_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_metrics_csv(output_dir / "benchmark_metrics.csv", summary)
    write_summary_markdown(
        output_dir / "benchmark_summary.md", config, summary, regulation_ir, routing, hardware
    )
    write_readme(output_dir / "README.md", config, summary)
    if all(
        all(arm in record["architectures"] for arm in ("Pure CAG", "Pure RAG"))
        for record in records
    ):
        checkpoint_path.unlink(missing_ok=True)
    logger.info("Selesai: %s", output_dir)


if __name__ == "__main__":
    main()
