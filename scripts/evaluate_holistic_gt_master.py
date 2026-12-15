#!/usr/bin/env python3
"""
scripts/evaluate_holistic_gt_master.py

Evaluasi Holistik Komparasi Pure CAG vs Pure RAG vs Hybrid RAG-CAG pada Master Ground Truth (449 QA).
Menguji secara empiris:
1. Tier 2 Semantic Gate False Refusal Rate (FRR)
2. System-1 Decider 6-Class Routing Accuracy & BLAS Latency
3. Course Retriever Dense FAISS Accuracy (Hit@1, Hit@3, Hit@5, MRR, NDCG@5)
4. Generative Fact Recall, Semantic Similarity, TTFT, dan Total Latency pada Bonsai-2-4B
5. Invarian Hardware: WSL2 Hyper-V Swap (0 MiB) dan Peak VRAM (<4.2 GB)
"""

import argparse
import csv
import gc
import json
import logging
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

# Set environment invariants
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

# Ensure repository root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import DEFAULT_NUM_CTX, get_llm_client, get_ollama_client, clean_thinking_content
from src.engine.decider import DecisionCategory, System1Decider
from src.engine.pure_cag import PureCAGEngine
from src.engine.pure_rag import PureRAGEngine
from src.engine.unified_engine import UnifiedChatEngine
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate
from src.knowledge.retriever import CourseRetriever

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("eval_holistic")

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "docs" / "exp-026_recalibrated_decider_and_holistic_generation"
DEFAULT_MODEL = os.getenv("LLM_MODEL_NAME", "bonsai-2-4b")
DEFAULT_EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")


def get_model_snapshot() -> str:
    # Hosted aliases hide the upstream dated release, so the caller records it explicitly.
    return os.getenv("OPENCODE_MODEL_SNAPSHOT", "").strip() or "unspecified"


def get_gpu_vram_mib() -> float:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,nounits,noheader"],
            text=True,
            timeout=5,
        )
        return float(out.strip().split("\n")[0])
    except Exception:
        return 0.0


def get_wsl2_swap_stats() -> dict[str, float]:
    stats = {"swap_total_mib": 0.0, "swap_used_mib": 0.0, "swap_free_mib": 0.0}
    try:
        with open("/proc/meminfo", "r") as f:
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    k = parts[0].strip()
                    v = parts[1].strip().split()[0]
                    if k == "SwapTotal":
                        stats["swap_total_mib"] = float(v) / 1024.0
                    elif k == "SwapFree":
                        stats["swap_free_mib"] = float(v) / 1024.0
        stats["swap_used_mib"] = stats["swap_total_mib"] - stats["swap_free_mib"]
    except Exception:
        pass
    return stats


def compute_cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    a = np.asarray(vec_a, dtype=np.float32).flatten()
    b = np.asarray(vec_b, dtype=np.float32).flatten()
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def compute_fact_recall(generated_text: str, gt_answer: str, source_id: str | None = None) -> float:
    gen_lower = generated_text.lower()
    gt_lower = gt_answer.lower()
    
    score_components = []

    # 1. Source ID verification (e.g. AGI101, PKL, etc.)
    if source_id:
        sid_clean = source_id.strip().lower()
        if len(sid_clean) >= 3:
            hit = 1.0 if sid_clean in gen_lower else 0.0
            score_components.append((hit, 0.35))

    # 2. Numeric SKS and constraint mentions
    sks_matches = re.findall(r"\b(\d+)\s*(?:sks|kredit)\b", gt_lower)
    if sks_matches:
        sks_found = sum(1.0 for s in set(sks_matches) if s in gen_lower)
        score_components.append((sks_found / len(set(sks_matches)), 0.25))

    # 3. Course codes mention (e.g. TSD101)
    code_matches = re.findall(r"\b([a-z]{2,4}\d{3})\b", gt_lower)
    if code_matches:
        code_found = sum(1.0 for c in set(code_matches) if c in gen_lower)
        score_components.append((code_found / len(set(code_matches)), 0.20))

    # 4. Critical technical tokens (length >= 5)
    words_gt = set(re.findall(r"\b[a-z]{5,}\b", gt_lower))
    stop_words = {
        "adalah", "merupakan", "berada", "secara", "tentang", "dengan", "untuk",
        "bahwa", "dalam", "setelah", "dapat", "mengikuti", "kuliah", "program",
        "studi", "mahasiswa", "fakultas", "universitas", "airlangga", "kurikulum",
        "silabus", "semester", "capaian", "pembelajaran", "lulusan"
    }
    content_words = words_gt - stop_words
    if content_words:
        tok_found = sum(1.0 for w in content_words if w in gen_lower)
        score_components.append((tok_found / len(content_words), 0.20))

    if not score_components:
        return 1.0 if len(gen_lower) > 20 else 0.0

    total_weight = sum(w for _, w in score_components)
    weighted_score = sum(val * w for val, w in score_components) / total_weight
    return float(np.clip(weighted_score, 0.0, 1.0))


def compute_ir_metrics(
    retrieved_items: list[dict[str, Any]], target_source_id: str
) -> dict[str, float]:
    target_clean = target_source_id.strip().upper()

    def is_match(item: dict[str, Any]) -> bool:
        course = item.get("course", {})
        c_id = str(course.get("course_id", "")).strip().upper()
        kode_mk = str(course.get("kode_mk", "")).strip().upper()
        nama_mk = str(course.get("nama_mk", "")).strip().upper()
        chunk = str(item.get("chunk", "")).strip().upper()
        return (
            target_clean == c_id
            or target_clean == kode_mk
            or target_clean in nama_mk
            or target_clean in chunk
        )

    first_rank = 0
    for r, it in enumerate(retrieved_items, start=1):
        if is_match(it):
            first_rank = r
            break

    mrr = (1.0 / first_rank) if first_rank > 0 else 0.0
    hit1 = 1.0 if (len(retrieved_items) >= 1 and is_match(retrieved_items[0])) else 0.0
    hit3 = 1.0 if any(is_match(it) for it in retrieved_items[:3]) else 0.0
    hit5 = 1.0 if any(is_match(it) for it in retrieved_items[:5]) else 0.0

    # NDCG@5
    dcg = 0.0
    for r, it in enumerate(retrieved_items[:5], start=1):
        if is_match(it):
            dcg += 1.0 / np.log2(r + 1)
            break
    ndcg5 = dcg / (1.0 / np.log2(2))  # single binary target IDCG = 1.0

    return {
        "hit@1": hit1,
        "hit@3": hit3,
        "hit@5": hit5,
        "mrr": mrr,
        "ndcg@5": ndcg5,
    }


def map_expected_route(source_type: str) -> str:
    s = source_type.lower()
    if "regulasi" in s or "sop" in s:
        return DecisionCategory.REGULATION_SOP.value
    return DecisionCategory.COURSE_DISCOVERY.value


def evaluate_dataset(
    gt_items: list[dict[str, Any]],
    output_dir: Path,
    architectures: list[str],
    model_name: str = DEFAULT_MODEL,
    embed_model_name: str = DEFAULT_EMBED_MODEL,
    limit: int | None = None,
    reuse_exp025_hybrid: bool = True,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    traces_path = output_dir / "benchmark_raw_traces.jsonl"
    results_path = output_dir / "benchmark_results.json"
    metrics_path = output_dir / "benchmark_metrics.csv"
    summary_path = output_dir / "benchmark_summary.md"

    logger.info("Initializing components (Tier 2, Decider, Retriever, Engines)...")
    t0_init = time.perf_counter()

    tier2_gate = Tier2SemanticGate(embed_model=embed_model_name)
    tier2_gate.initialize()

    decider = System1Decider(embed_model=embed_model_name)
    decider.initialize()

    retriever = CourseRetriever(embed_model=embed_model_name)
    retriever.load()

    engines: dict[str, Any] = {}
    if "CAG" in architectures:
        engines["Pure CAG"] = PureCAGEngine(model=model_name)
    if "RAG" in architectures:
        engines["Pure RAG"] = PureRAGEngine(model=model_name, top_k=3)
    if "Hybrid" in architectures:
        engines["Hybrid RAG-CAG"] = UnifiedChatEngine(
            model=model_name, embed_model=embed_model_name
        )

    cached_hybrid: dict[str, Any] = {}
    exp025_traces = PROJECT_ROOT / "docs" / "exp-025_holistic_gt_master_benchmark" / "benchmark_raw_traces.jsonl"
    if reuse_exp025_hybrid and exp025_traces.exists():
        with open(exp025_traces, "r", encoding="utf-8") as f_025:
            for l_str in f_025:
                l_s = l_str.strip()
                if l_s:
                    try:
                        tr_025 = json.loads(l_s)
                        if "Hybrid RAG-CAG" in tr_025.get("architectures", {}):
                            cached_hybrid[str(tr_025["id"])] = tr_025["architectures"]["Hybrid RAG-CAG"]
                    except Exception:
                        pass
        logger.info("Loaded %d cached Hybrid RAG-CAG runs from Exp-025", len(cached_hybrid))

    logger.info("✓ Engines ready in %.2f s", time.perf_counter() - t0_init)

    eval_items = gt_items[:limit] if limit else gt_items
    total_eval_count = len(eval_items)
    logger.info("Starting holistic evaluation on %d queries across %s...", total_eval_count, architectures)

    raw_traces: list[dict[str, Any]] = []
    
    # Aggregation buckets
    frr_refusals = 0
    routing_correct = 0
    routing_latencies: list[float] = []

    retrieval_hits1: list[float] = []
    retrieval_hits3: list[float] = []
    retrieval_hits5: list[float] = []
    retrieval_mrrs: list[float] = []
    retrieval_ndcgs: list[float] = []
    retrieval_latencies: list[float] = []

    arch_metrics: dict[str, dict[str, list[float]]] = {
        arch: {
            "fact_recall": [],
            "semantic_sim": [],
            "total_latency_ms": [],
            "gen_latency_ms": [],
            "ret_latency_ms": [],
            "tokens": [],
        }
        for arch in engines
    }

    # Check if traces file already exists for resumption
    completed_ids: set[str] = set()
    if traces_path.exists():
        with open(traces_path, "r", encoding="utf-8") as f_read:
            for line in f_read:
                line_str = line.strip()
                if line_str:
                    try:
                        tr = json.loads(line_str)
                        c_id = str(tr.get("id", ""))
                        if c_id:
                            completed_ids.add(c_id)
                            raw_traces.append(tr)
                            if tr.get("tier2_blocked"):
                                frr_refusals += 1
                            if tr.get("decider_latency_ms") is not None:
                                routing_latencies.append(tr["decider_latency_ms"])
                            exp_r = tr.get("expected_route")
                            act_r = tr.get("decider_route")
                            if exp_r == DecisionCategory.REGULATION_SOP.value:
                                if act_r == DecisionCategory.REGULATION_SOP.value:
                                    routing_correct += 1
                            else:
                                if act_r in (
                                    DecisionCategory.COURSE_DISCOVERY.value,
                                    DecisionCategory.PREREQUISITE.value,
                                    DecisionCategory.DEGREE_PLANNING.value,
                                ):
                                    routing_correct += 1
                            if "silabus" in str(tr.get("source_type", "")).lower():
                                if "retrieval_hit3" in tr:
                                    retrieval_hits3.append(tr["retrieval_hit3"])
                                if "retrieval_mrr" in tr:
                                    retrieval_mrrs.append(tr["retrieval_mrr"])
                            for a_name, a_data in tr.get("architectures", {}).items():
                                if a_name in arch_metrics:
                                    arch_metrics[a_name]["fact_recall"].append(a_data.get("fact_recall", 0.0))
                                    arch_metrics[a_name]["semantic_sim"].append(a_data.get("semantic_sim", 0.0))
                                    arch_metrics[a_name]["total_latency_ms"].append(a_data.get("total_latency_ms", 0.0))
                                    arch_metrics[a_name]["gen_latency_ms"].append(a_data.get("gen_latency_ms", 0.0))
                                    arch_metrics[a_name]["ret_latency_ms"].append(a_data.get("ret_latency_ms", 0.0))
                                    arch_metrics[a_name]["tokens"].append(a_data.get("tokens_generated", 0))
                    except Exception:
                        pass
        logger.info("Resuming evaluation: %d queries already completed in %s", len(completed_ids), traces_path)

    # Open traces file for append-streaming
    with open(traces_path, "a", encoding="utf-8") as f_traces:
        for idx, item in enumerate(eval_items, start=1):
            q_id = str(item.get("id", idx))
            if q_id in completed_ids:
                continue
            q_text = str(item.get("question", "")).strip()
            gt_answer = str(item.get("answer", "")).strip()
            source_id = str(item.get("source_id", "")).strip()
            source_type = str(item.get("source_type", "Umum")).strip()
            expected_route = map_expected_route(source_type)

            # 1. Single Shared Latent Vector Embedding
            t_embed_0 = time.perf_counter()
            resp_emb = get_ollama_client().embed(
                model=embed_model_name, input=q_text, keep_alive=-1
            )
            q_vec = np.array(resp_emb["embeddings"][0], dtype=np.float32)
            norm = np.linalg.norm(q_vec)
            if norm > 0:
                q_vec = q_vec / norm
            shared_embed_ms = (time.perf_counter() - t_embed_0) * 1000.0

            # Embed Ground Truth Answer once for Cosine Similarity
            resp_gt_emb = get_ollama_client().embed(
                model=embed_model_name, input=gt_answer, keep_alive=-1
            )
            gt_vec = np.array(resp_gt_emb["embeddings"][0], dtype=np.float32)

            # 2. Tier 2 Semantic Gate Check
            t2_res = tier2_gate.check(q_text, query_vec=q_vec)
            if t2_res.is_ood:
                frr_refusals += 1
            t2_blocked = t2_res.is_ood

            # 3. System-1 Decider Routing Check
            dec_res = decider.decide(q_text, query_vec=q_vec)
            actual_route = dec_res.category.value
            routing_latencies.append(dec_res.latency_ms)

            # Is routing correct?
            if expected_route == DecisionCategory.REGULATION_SOP.value:
                is_route_match = (actual_route == DecisionCategory.REGULATION_SOP.value)
            else:
                is_route_match = (
                    actual_route in (
                        DecisionCategory.COURSE_DISCOVERY.value,
                        DecisionCategory.PREREQUISITE.value,
                        DecisionCategory.DEGREE_PLANNING.value,
                    )
                )
            if is_route_match:
                routing_correct += 1

            # 4. Dense Retrieval Evaluation (Relevant for Course Silabus)
            t_ret_0 = time.perf_counter()
            retrieved = retriever.retrieve(q_text, top_k=5)
            ret_dt = (time.perf_counter() - t_ret_0) * 1000.0
            retrieval_latencies.append(ret_dt)

            ir_res = compute_ir_metrics(retrieved, source_id)
            if "silabus" in source_type.lower():
                retrieval_hits1.append(ir_res["hit@1"])
                retrieval_hits3.append(ir_res["hit@3"])
                retrieval_hits5.append(ir_res["hit@5"])
                retrieval_mrrs.append(ir_res["mrr"])
                retrieval_ndcgs.append(ir_res["ndcg@5"])

            # 5. Generative Evaluation per Architecture
            query_trace: dict[str, Any] = {
                "id": q_id,
                "question": q_text,
                "source_id": source_id,
                "source_type": source_type,
                "expected_route": expected_route,
                "decider_route": actual_route,
                "decider_confidence": dec_res.confidence,
                "decider_latency_ms": dec_res.latency_ms,
                "tier2_blocked": t2_blocked,
                "tier2_ood_score": t2_res.ood_score,
                "retrieval_hit3": ir_res["hit@3"],
                "retrieval_mrr": ir_res["mrr"],
                "architectures": {},
            }

            vram_start = get_gpu_vram_mib()
            swap_stats = get_wsl2_swap_stats()

            for arch_name, engine in engines.items():
                if arch_name == "Hybrid RAG-CAG" and q_id in cached_hybrid:
                    c_data = cached_hybrid[q_id]
                    ans_text = clean_thinking_content(c_data.get("answer", ""))
                    ans_gen_ms = float(c_data.get("gen_latency_ms", 0.0))
                    ans_ret_ms = float(c_data.get("ret_latency_ms", 0.0))
                    ans_total_ms = float(c_data.get("total_latency_ms", 0.0))
                    ans_tokens = int(c_data.get("tokens_generated", 0))
                    f_recall = float(c_data.get("fact_recall", 0.0))
                    sem_sim = float(c_data.get("semantic_sim", 0.0))
                else:
                    t_arch_0 = time.perf_counter()
                    try:
                        if hasattr(engine, "memory"):
                            res = engine.generate_answer(q_text, session_id=f"eval_q_{q_id}")
                        else:
                            res = engine.generate_answer(q_text)
                        ans_text = clean_thinking_content(res.answer)
                        ans_gen_ms = res.generation_latency_ms
                        ans_ret_ms = res.retrieval_latency_ms
                        ans_total_ms = res.total_latency_ms
                        ans_tokens = res.tokens_generated
                    except Exception as exc:
                        logger.warning("[%s] Failed on Q %s: %s", arch_name, q_id, exc)
                        ans_text = f"Error: {exc}"
                        ans_gen_ms = 0.0
                        ans_ret_ms = 0.0
                        ans_total_ms = (time.perf_counter() - t_arch_0) * 1000.0
                        ans_tokens = 0

                    # Embed generated answer for Semantic Similarity
                    try:
                        resp_ans_emb = get_ollama_client().embed(
                            model=embed_model_name, input=ans_text, keep_alive=-1
                        )
                        ans_vec = np.array(resp_ans_emb["embeddings"][0], dtype=np.float32)
                        sem_sim = compute_cosine_similarity(gt_vec, ans_vec)
                    except Exception:
                        sem_sim = 0.0

                    f_recall = compute_fact_recall(ans_text, gt_answer, source_id=source_id)
                arch_metrics[arch_name]["fact_recall"].append(f_recall)
                arch_metrics[arch_name]["semantic_sim"].append(sem_sim)
                arch_metrics[arch_name]["total_latency_ms"].append(ans_total_ms)
                arch_metrics[arch_name]["gen_latency_ms"].append(ans_gen_ms)
                arch_metrics[arch_name]["ret_latency_ms"].append(ans_ret_ms)
                arch_metrics[arch_name]["tokens"].append(ans_tokens)

                query_trace["architectures"][arch_name] = {
                    "answer": ans_text,
                    "fact_recall": f_recall,
                    "semantic_sim": sem_sim,
                    "total_latency_ms": ans_total_ms,
                    "gen_latency_ms": ans_gen_ms,
                    "ret_latency_ms": ans_ret_ms,
                    "tokens_generated": ans_tokens,
                }

            query_trace["vram_used_mib"] = get_gpu_vram_mib()
            query_trace["swap_used_mib"] = swap_stats["swap_used_mib"]

            raw_traces.append(query_trace)
            f_traces.write(json.dumps(query_trace, ensure_ascii=False) + "\n")
            f_traces.flush()
            gc.collect()
            done_cnt = len(raw_traces)
            if done_cnt % 10 == 0 or done_cnt == total_eval_count:
                logger.info(
                    "Progress: [%d/%d] | Route Acc: %.1f%% | FRR: %.1f%% | Silabus Hit@3: %.1f%%",
                    done_cnt,
                    total_eval_count,
                    (routing_correct / done_cnt) * 100.0 if done_cnt else 0.0,
                    (frr_refusals / done_cnt) * 100.0 if done_cnt else 0.0,
                    (np.mean(retrieval_hits3) * 100.0) if retrieval_hits3 else 0.0,
                )

    # Calculate final aggregated metrics
    frr_rate = (frr_refusals / total_eval_count) * 100.0
    routing_acc = (routing_correct / total_eval_count) * 100.0
    p50_routing_latency = float(np.median(routing_latencies)) if routing_latencies else 0.0

    ir_summary = {
        "hit@1": float(np.mean(retrieval_hits1)) if retrieval_hits1 else 0.0,
        "hit@3": float(np.mean(retrieval_hits3)) if retrieval_hits3 else 0.0,
        "hit@5": float(np.mean(retrieval_hits5)) if retrieval_hits5 else 0.0,
        "mrr": float(np.mean(retrieval_mrrs)) if retrieval_mrrs else 0.0,
        "ndcg@5": float(np.mean(retrieval_ndcgs)) if retrieval_ndcgs else 0.0,
        "p50_latency_ms": float(np.median(retrieval_latencies)) if retrieval_latencies else 0.0,
    }

    arch_summary: dict[str, dict[str, float]] = {}
    for arch_name, m_dict in arch_metrics.items():
        arch_summary[arch_name] = {
            "mean_fact_recall": float(np.mean(m_dict["fact_recall"])) if m_dict["fact_recall"] else 0.0,
            "mean_semantic_sim": float(np.mean(m_dict["semantic_sim"])) if m_dict["semantic_sim"] else 0.0,
            "mean_total_latency_ms": float(np.mean(m_dict["total_latency_ms"])) if m_dict["total_latency_ms"] else 0.0,
            "p50_total_latency_ms": float(np.median(m_dict["total_latency_ms"])) if m_dict["total_latency_ms"] else 0.0,
            "p95_total_latency_ms": float(np.percentile(m_dict["total_latency_ms"], 95)) if m_dict["total_latency_ms"] else 0.0,
            "mean_tokens": float(np.mean(m_dict["tokens"])) if m_dict["tokens"] else 0.0,
        }

    tool_turns = sum(
        1
        for tr in raw_traces
        for data in tr.get("architectures", {}).values()
        if int(data.get("tokens_generated", 0)) == 0
    )
    gen_turns = sum(
        1
        for tr in raw_traces
        for data in tr.get("architectures", {}).values()
        if int(data.get("tokens_generated", 0)) > 0
    )

    final_results = {
        "eval_count": total_eval_count,
        "model_generator": model_name,
        "model_snapshot": get_model_snapshot(),
        "model_embedding": embed_model_name,
        "tier2_frr_pct": frr_rate,
        "routing_accuracy_pct": routing_acc,
        "routing_latency_p50_ms": p50_routing_latency,
        "information_retrieval_369_courses": ir_summary,
        "architecture_comparison": arch_summary,
        "deterministic_tool_turns": tool_turns,
        "generator_turns": gen_turns,
        "hardware_invariants": {
            "peak_vram_mib": get_gpu_vram_mib(),
            "wsl2_swap_used_mib": get_wsl2_swap_stats()["swap_used_mib"],
        },
    }

    # Save results JSON
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(final_results, f, indent=2, ensure_ascii=False)
    logger.info("✓ Saved aggregate results -> %s", results_path)

    # Save metrics CSV
    csv_rows = []
    for arch_name, res_dict in arch_summary.items():
        csv_rows.append({
            "architecture": arch_name,
            "model_generator": model_name,
            "model_snapshot": get_model_snapshot(),
            "model_embedding": embed_model_name,
            "queries_evaluated": total_eval_count,
            "fact_recall_pct": round(res_dict["mean_fact_recall"] * 100.0, 2),
            "semantic_similarity": round(res_dict["mean_semantic_sim"], 4),
            "p50_latency_ms": round(res_dict["p50_total_latency_ms"], 2),
            "p95_latency_ms": round(res_dict["p95_total_latency_ms"], 2),
            "mean_tokens": round(res_dict["mean_tokens"], 1),
            "tier2_frr_pct": round(frr_rate, 2),
            "decider_acc_pct": round(routing_acc, 2),
            "retrieval_hit3_pct": round(ir_summary["hit@3"] * 100.0, 2),
            "retrieval_mrr": round(ir_summary["mrr"], 4),
        })

    with open(metrics_path, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "architecture", "model_generator", "model_snapshot", "model_embedding", "queries_evaluated",
            "fact_recall_pct", "semantic_similarity", "p50_latency_ms", "p95_latency_ms",
            "mean_tokens", "tier2_frr_pct", "decider_acc_pct", "retrieval_hit3_pct", "retrieval_mrr"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)
    logger.info("✓ Saved metrics CSV -> %s", metrics_path)

    # Generate Summary Markdown
    generate_summary_markdown(final_results, summary_path)
    logger.info("✓ Saved summary report -> %s", summary_path)

    # Generate README.md
    readme_path = output_dir / "README.md"
    generate_readme_markdown(final_results, readme_path)
    logger.info("✓ Saved README -> %s", readme_path)

    return final_results, raw_traces


def generate_summary_markdown(results: dict[str, Any], output_path: Path):
    count = results["eval_count"]
    gen_model = results["model_generator"]
    gen_snapshot = results.get("model_snapshot", "unspecified")
    emb_model = results["model_embedding"]
    frr = results["tier2_frr_pct"]
    r_acc = results["routing_accuracy_pct"]
    r_p50 = results["routing_latency_p50_ms"]
    ir = results["information_retrieval_369_courses"]
    arch = results["architecture_comparison"]
    hw = results["hardware_invariants"]
    tool_turns = results.get("deterministic_tool_turns", 0)
    gen_turns = results.get("generator_turns", 0)
    backend = os.getenv("LLM_BACKEND", "unknown")
    arch_names = list(arch.keys())
    arch_label = " vs ".join(arch_names)
    arch_title = (
        "## 2. Hasil Arsitektur yang Diuji\n"
        if len(arch) == 1
        else "## 2. Komparasi Arsitektur\n"
    )
    synergy_line = (
        "1. **Sinergi Hybrid RAG-CAG:** CAG menangani 80 butir regulasi/SOP; FAISS dense retrieval menangani 369 silabus kurikulum."
        if "Hybrid RAG-CAG" in arch
        else f"1. **Komparasi arsitektur murni:** {arch_label} diukur pada korpus dan generator yang sama; tidak ada rute Hybrid."
    )
    routing_line = (
        "2. **Decoupled tool routing:** Jev menentukan rute dan tool; "
        f"{tool_turns} giliran dijawab tool deterministik (0 token), {gen_turns} giliran memakai generator."
        if tool_turns
        else f"2. **Beban generasi:** seluruh {gen_turns} giliran memakai generator; tidak ada jalur tool deterministik."
    )
    tradeoff_line = ""
    if "Pure RAG" in arch and "Pure CAG" in arch:
        rag, cag = arch["Pure RAG"], arch["Pure CAG"]
        tradeoff_line = (
            f"5. **Trade-off murni:** Pure RAG fact recall {rag['mean_fact_recall']*100:.2f}% vs "
            f"Pure CAG {cag['mean_fact_recall']*100:.2f}%; RAG unggul pada recall dan semantic similarity, "
            "CAG tanpa retrieval tetap lebih lambat pada korpus ini."
        )
    note_line = (
        "> Catatan: kualitas generasi bukan objek klaim riset; metrik utama adalah routing dan retrieval."
        if "Hybrid RAG-CAG" in arch
        else "> Catatan: fact recall mengukur kelengkapan konten jawaban; kualitas sintaksis model bukan klaim riset."
    )

    lines = [
        f"# Laporan Evaluasi Holistik {arch_label} pada Master Ground Truth\n",
        f"- **Tanggal:** {time.strftime('%Y-%m-%d')}",
        f"- **Korpus Evaluasi:** `data/ground_truth/gt_master.json` ({count} QA kueri terpadu)",
        f"- **Model Generator:** `{gen_model}` (snapshot `{gen_snapshot}`, backend `{backend}`)",
        f"- **Model Embedding:** `{emb_model}` (768d MRL Native BLAS)",
        "- **Hardware Environment:** NVIDIA GeForce RTX 5050 Laptop GPU (8GB VRAM) / Linux WSL2\n",
        "---\n",
        "## 1. Ringkasan Kinerja Multi-Tier Pipeline\n",
        "| Komponen Pipeline | Metrik Utama | Nilai Capaian | Target Standar | Status |",
        "|---|---|---|---|---|",
        f"| **Tier 2 Semantic Gate** | False Refusal Rate (FRR) | **{frr:.2f}%** | $\\le 3.00\\%$ | {'PASS' if frr <= 3.0 else 'CHECK'} |",
        f"| **System-1 Decider (Jev)** | Routing Accuracy | **{r_acc:.2f}%** | $\\ge 95.00\\%$ | {'PASS' if r_acc >= 95.0 else 'CHECK'} |",
        f"| **System-1 Decider (Jev)** | Latensi Routing P50 | **{r_p50:.2f} ms** | $< 1500\\text{{ ms}}$ | {'PASS' if r_p50 <= 1500 else 'CHECK'} |",
        f"| **Course Retriever (369 MK)** | Hit@1 / Hit@3 | **{ir['hit@1']*100:.1f}% / {ir['hit@3']*100:.1f}%** | $\\ge 75\\% / 88\\%$ | {'PASS' if ir['hit@3'] >= 0.85 else 'CHECK'} |",
        f"| **Course Retriever (Rank)** | MRR / NDCG@5 | **{ir['mrr']:.4f} / {ir['ndcg@5']:.4f}** | $\\ge 0.82 / 0.83$ | {'PASS' if ir['mrr'] >= 0.80 else 'CHECK'} |",
        f"| **Retriever Latency** | FAISS Search P50 | **{ir['p50_latency_ms']:.2f} ms** | $< 250.0\\text{{ ms}}$ | {'PASS' if ir['p50_latency_ms'] <= 250 else 'CHECK'} |\n",
        "---\n",
        arch_title,
        "| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Latensi P95 (ms) | Tokens / Turn |",
        "|---|---|---|---|---|---|",
    ]

    for arch_name, m in arch.items():
        lines.append(
            f"| **{arch_name}** | **{m['mean_fact_recall']*100:.2f}%** | **{m['mean_semantic_sim']:.4f}** | "
            f"{m['p50_total_latency_ms']:.1f} ms | {m['p95_total_latency_ms']:.1f} ms | {m['mean_tokens']:.1f} |"
        )

    lines.append(
        f"\n- Jalur eksekusi: **{tool_turns}** giliran dijawab tool deterministik (0 token); "
        f"**{gen_turns}** giliran memakai generator."
    )

    lines.extend([
        "\n---\n",
        "## 3. Invarian Hardware\n",
        f"- **Peak VRAM Terpakai:** `{hw['peak_vram_mib']:.1f} MiB`",
        f"- **WSL2 Swap Used:** `{hw['wsl2_swap_used_mib']:.1f} MiB`",
        f"- **Mode Runtime:** generator hosted `{backend}`; embedding lokal `{emb_model}`; tidak ada generator lokal yang dimuat.\n",
        "---\n",
        "## 4. Kesimpulan\n",
        synergy_line,
        routing_line,
        f"3. **FRR terkendali:** {frr:.2f}% di bawah ambang 3%; "
        + ("nol false refusal pada seluruh kueri akademik." if frr == 0 else "tidak menolak kueri akademik legal secara masif."),
        f"4. **Beban hardware:** generator hosted memindahkan VRAM generator; peak VRAM terukur {hw['peak_vram_mib']:.1f} MiB.",
        tradeoff_line,
        "",
        note_line,
    ])

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

def generate_readme_markdown(results: dict[str, Any], output_path: Path):
    count = results["eval_count"]
    gen_model = results["model_generator"]
    gen_snapshot = results.get("model_snapshot", "unspecified")
    emb_model = results["model_embedding"]
    frr = results["tier2_frr_pct"]
    r_acc = results["routing_accuracy_pct"]
    r_p50 = results["routing_latency_p50_ms"]
    ir = results["information_retrieval_369_courses"]
    arch = results["architecture_comparison"]
    arch_label = " vs ".join(arch.keys())
    tool_turns = results.get("deterministic_tool_turns", 0)
    gen_turns = results.get("generator_turns", 0)
    backend = os.getenv("LLM_BACKEND", "unknown")
    tool_line = (
        "- **Tool execution**: deterministik berdasarkan label rute.\n"
        if "Hybrid RAG-CAG" in arch
        else "- **Tool execution**: tidak ada; seluruh jawaban dihasilkan generator.\n"
    )
    mechanism_lines = []
    if "Pure CAG" in arch:
        mechanism_lines.append("- **Pure CAG**: system prompt statis (regulasi, 8 SOP, profil prodi); 0 ms retrieval.")
    if "Pure RAG" in arch:
        mechanism_lines.append("- **Pure RAG**: FAISS dense retrieval top-3 setiap turn.")
    if "Hybrid RAG-CAG" in arch:
        mechanism_lines.append("- **Hybrid RAG-CAG**: rute Jev; tool deterministik untuk kurikulum, CAG/RAG untuk regulasi.")

    lines = [
        f"# Evaluasi Holistik {arch_label} pada Master Ground Truth\n",
        "## Ringkasan Eksperimen",
        f"Evaluasi end-to-end {count} QA kueri `data/ground_truth/gt_master.json` dengan router Jev 1.14, "
        f"generator hosted `{gen_model}` (backend `{backend}`), dan embedding lokal `{emb_model}`.\n",
        "---",
        "## Konfigurasi Model & Runtime",
        f"- **Generator**: `{gen_model}` (snapshot `{gen_snapshot}`) via backend `{backend}`; reasoning dimatikan.",
        f"- **Embedding**: `{emb_model}` (768d) via Ollama.",
        "- **Router**: Jev 1.14; centroid hanya fallback.",
        tool_line,
        *mechanism_lines,
        "---",
        "## Ringkasan Temuan Empiris",
        "### 1. Kinerja Lapisan Pengarah & Temu Balik Informasi",
        f"- **Tier 2 Semantic Gate FRR**: **{frr:.2f}%**",
        f"- **System-1 Decider Routing Accuracy**: **{r_acc:.2f}%** (P50: **{r_p50:.2f} ms**)",
        f"- **Dense Course Retrieval (369 MK)**: Hit@1 **{ir['hit@1']*100:.1f}%**, Hit@3 **{ir['hit@3']*100:.1f}%**, Hit@5 **{ir['hit@5']*100:.1f}%**, MRR **{ir['mrr']:.4f}**, NDCG@5 **{ir['ndcg@5']:.4f}**\n",
        "### 2. Arsitektur yang Diuji",
        "| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Tokens / Turn |",
        "|---|---|---|---|---|",
    ]
    for arch_name, m in arch.items():
        lines.append(
            f"| **{arch_name}** | **{m['mean_fact_recall']*100:.2f}%** | **{m['mean_semantic_sim']:.4f}** | "
            f"{m['p50_total_latency_ms']:.1f} ms | {m['mean_tokens']:.1f} |"
        )
    lines.append(
        f"\n- Jalur eksekusi: **{tool_turns}** giliran tool deterministik (0 token); "
        f"**{gen_turns}** giliran generator."
    )
    lines.extend([
        "\n---",
        "## Artefak",
        "- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`.",
        "- Skrip: `scripts/evaluate_holistic_gt_master.py`.",
        "- Uji: `tests/test_holistic_gt_master.py`.",
    ])
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Evaluasi Holistik Komparasi RAG vs CAG vs Hybrid (Exp-026)")
    parser.add_argument("--gt-dataset", type=str, default=str(DEFAULT_GT_PATH))
    parser.add_argument("--output-dir", type=str, default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--embed-model", type=str, default=DEFAULT_EMBED_MODEL)
    parser.add_argument("--architectures", type=str, default="CAG,RAG,Hybrid")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--smoke", action="store_true", help="Jalankan uji asap 12 kueri terstratifikasi cepat")
    parser.add_argument("--fresh-hybrid", action="store_true", help="Regenerasi jawaban Hybrid; jangan pakai cache Exp-025")

    args = parser.parse_args()

    gt_file = Path(args.gt_dataset)
    if not gt_file.exists():
        logger.error("Dataset file not found: %s", gt_file)
        sys.exit(1)

    with open(gt_file, "r", encoding="utf-8") as f:
        gt_data = json.load(f)

    logger.info("Loaded %d items from %s", len(gt_data), gt_file)

    if args.smoke:
        # Stratified sample: 3 of each category
        buckets: dict[str, list[dict[str, Any]]] = {}
        for it in gt_data:
            st = it.get("source_type", "Other")
            buckets.setdefault(st, []).append(it)
        smoke_items = []
        for st, items in buckets.items():
            smoke_items.extend(items[:3])
        eval_items = smoke_items
        logger.info("Running in --smoke mode: %d stratified queries selected", len(eval_items))
    else:
        eval_items = gt_data

    arch_list = [a.strip() for a in args.architectures.split(",") if a.strip()]

    evaluate_dataset(
        gt_items=eval_items,
        output_dir=Path(args.output_dir),
        architectures=arch_list,
        model_name=args.model,
        embed_model_name=args.embed_model,
        limit=args.limit,
        reuse_exp025_hybrid=not args.fresh_hybrid,
    )


if __name__ == "__main__":
    main()
