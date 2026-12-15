import os

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import csv
import hashlib
import json
import time
import urllib.request
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
GT_PATH = REPO_ROOT / "data/ground_truth/gt_master.json"
TRACE_PATH = REPO_ROOT / "docs/exp-046_e2e_full_449_revalidation/benchmark_raw_traces.jsonl"
OUT_DIR = REPO_ROOT / "docs/exp-052_second_embedding_semantic"
_raw_host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_HOST = _raw_host if "://" in _raw_host else f"http://{_raw_host}"
PRIMARY_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
SECOND_MODEL = "qwen3-embedding:0.6b"
ARCH = "Hybrid RAG-CAG"
BATCH = 32


def compute_cosine_similarity(vec_a, vec_b) -> float:
    a = np.asarray(vec_a, dtype=np.float32).flatten()
    b = np.asarray(vec_b, dtype=np.float32).flatten()
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def embed_texts(texts, model, host=OLLAMA_HOST, progress=False, label=""):
    vectors = []
    total = len(texts)
    for start in range(0, total, BATCH):
        chunk = texts[start:start + BATCH]
        payload = json.dumps({"model": model, "input": chunk, "keep_alive": -1}).encode()
        req = urllib.request.Request(f"{host}/api/embed", data=payload,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read())
        vectors.extend(np.asarray(v, dtype=np.float32) for v in data["embeddings"])
        if progress:
            done = min(start + BATCH, total)
            print(f"\r[{done}/{total}] {label or model} embedded", end="", flush=True)
    if progress:
        print()
    return vectors


def load_items(gt_path=GT_PATH, trace_path=TRACE_PATH):
    gt = {row["id"]: row for row in json.loads(Path(gt_path).read_text(encoding="utf-8"))}
    items = []
    for line in Path(trace_path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        trace = json.loads(line)
        gt_row = gt.get(trace["id"])
        hybrid = trace.get("architectures", {}).get(ARCH, {})
        reference = (gt_row or {}).get("answer", "")
        system = hybrid.get("answer", "")
        if not reference or not system:
            continue
        items.append({
            "id": trace["id"],
            "source_type": trace.get("source_type", ""),
            "reference": reference,
            "system": system,
            "stored_semantic_sim": hybrid.get("semantic_sim"),
        })
    return items


def summarise(rows):
    def mean(key, subset):
        vals = [r[key] for r in subset if r.get(key) is not None]
        return float(np.mean(vals)) if vals else 0.0

    primary = np.array([r["semantic_primary"] for r in rows], dtype=np.float64)
    second = np.array([r["semantic_second"] for r in rows], dtype=np.float64)
    corr = float(np.corrcoef(primary, second)[0, 1]) if len(rows) > 1 else 0.0
    by_stratum = {}
    for source_type in sorted({r["source_type"] for r in rows}):
        subset = [r for r in rows if r["source_type"] == source_type]
        by_stratum[source_type] = {
            "n": len(subset),
            "primary_mean": mean("semantic_primary", subset),
            "second_mean": mean("semantic_second", subset),
        }
    return {
        "n": len(rows),
        "primary_mean": float(primary.mean()) if len(rows) else 0.0,
        "second_mean": float(second.mean()) if len(rows) else 0.0,
        "mean_delta_second_minus_primary": float((second - primary).mean()) if len(rows) else 0.0,
        "pearson_r": corr,
        "stored_primary_mean": mean("stored_semantic_sim", rows),
        "by_source_type": by_stratum,
    }


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    items = load_items()
    print(f"items={len(items)} primary={PRIMARY_MODEL} second={SECOND_MODEL}")
    rows = []
    sims_by_model = {}
    for key, model in [("semantic_primary", PRIMARY_MODEL), ("semantic_second", SECOND_MODEL)]:
        t0 = time.perf_counter()
        ref_vecs = embed_texts([it["reference"] for it in items], model, progress=True, label=model)
        sys_vecs = embed_texts([it["system"] for it in items], model, progress=True, label=model)
        sims_by_model[key] = [compute_cosine_similarity(r, s) for r, s in zip(ref_vecs, sys_vecs)]
        print(f"{model}: {(time.perf_counter() - t0):.1f}s for {len(items)} pairs")
    for i, it in enumerate(items):
        rows.append({
            "id": it["id"],
            "source_type": it["source_type"],
            "semantic_primary": sims_by_model["semantic_primary"][i],
            "semantic_second": sims_by_model["semantic_second"][i],
            "stored_semantic_sim": it["stored_semantic_sim"],
        })

    summary = summarise(rows)
    results = {
        "eval_count": summary["n"],
        "primary_model": PRIMARY_MODEL,
        "second_model": SECOND_MODEL,
        "source_traces": str(TRACE_PATH.relative_to(REPO_ROOT)),
        "gt_sha256": sha256_of(GT_PATH),
        "traces_sha256": sha256_of(TRACE_PATH),
        **summary,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "benchmark_metrics.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "source_type", "semantic_primary", "semantic_second", "semantic_stored"])
        for r in rows:
            w.writerow([r["id"], r["source_type"], f"{r['semantic_primary']:.6f}",
                        f"{r['semantic_second']:.6f}",
                        "" if r["stored_semantic_sim"] is None else f"{r['stored_semantic_sim']:.6f}"])
    with open(OUT_DIR / "benchmark_raw_traces.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    lines = [
        "# Second-Embedding Semantic Similarity (Cross-Check)",
        "",
        f"- Primary model: `{PRIMARY_MODEL}`; second model: `{SECOND_MODEL}` (Ollama lokal).",
        f"- Items: {summary['n']} (pasangan referensi vs jawaban Hybrid dari trace Exp-046).",
        "",
        "| Model | Mean semantic similarity |",
        "|---|---|",
        f"| {PRIMARY_MODEL} (recomputed) | {summary['primary_mean']:.4f} |",
        f"| {PRIMARY_MODEL} (stored, Exp-046) | {summary['stored_primary_mean']:.4f} |",
        f"| {SECOND_MODEL} | {summary['second_mean']:.4f} |",
        "",
        f"- Delta (second - primary): {summary['mean_delta_second_minus_primary']:+.4f}",
        f"- Pearson r antar-similarity per item: {summary['pearson_r']:.4f}",
        "",
        "| Source type | n | Primary | Second |",
        "|---|---|---|---|",
    ]
    for st, v in summary["by_source_type"].items():
        lines.append(f"| {st} | {v['n']} | {v['primary_mean']:.4f} | {v['second_mean']:.4f} |")
    lines += [
        "",
        "Interpretation: see EXPERIMENT_LEDGER Exp-052.",
        "",
    ]
    (OUT_DIR / "benchmark_summary.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT_DIR / "README.md").write_text(
        "# Exp-052 — Second-Embedding Semantic Similarity\n\n"
        "Recompute semantic similarity (reference vs Hybrid system answer, 449 items from the\n"
        "Exp-046 traces) with a second embedding model (`qwen3-embedding:0.6b`) and compare\n"
        "against the primary model (`nomic-embed-text-v2-moe`) recomputed on identical texts.\n"
        "Script: `scripts/evaluate_second_embedding_semantic.py`. No generation is run.\n",
        encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
