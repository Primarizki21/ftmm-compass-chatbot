#!/usr/bin/env python3
"""Sensitivity of retrieval parameters with literature standards as baseline (Exp-061)."""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client
from src.knowledge.bm25 import BM25Okapi
from src.knowledge.regulation_retriever import get_regulation_retriever
from src.knowledge.retriever import get_course_retriever

GT = PROJECT_ROOT / "data" / "ground_truth"
REG_TRACES = PROJECT_ROOT / "docs" / "exp-041_cag_regulation_stratified" / "benchmark_raw_traces.jsonl"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-061_retriever_parameter_sensitivity"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
PRODUCTION = {
    "course_top_k": 3,
    "hybrid_top_k": 5,
    "k_rrf": 60,
    "weight_dense": 1.0,
    "weight_sparse": 1.0,
    "regulation_score_cutoff": 0.45,
    "regulation_top_k": 3,
}
K_RRF_GRID = [10, 20, 40, 60, 80, 100, 200]
WEIGHT_GRID = [(1.0, 1.0), (1.5, 1.0), (1.0, 1.5), (0.5, 1.0), (1.0, 0.5)]
CUTOFF_GRID = np.round(np.arange(0.25, 0.651, 0.01), 2)
BATCH_SIZE = 32


def embed_queries(queries: list[str]) -> np.ndarray:
    client = get_ollama_client()
    vectors: list[np.ndarray] = []
    start = time.perf_counter()
    for i in range(0, len(queries), BATCH_SIZE):
        resp = client.embed(model=EMBED_MODEL, input=queries[i : i + BATCH_SIZE], keep_alive=-1)
        vectors.extend(np.asarray(resp["embeddings"], dtype=np.float32))
        done = min(i + BATCH_SIZE, len(queries))
        rate = done / max(time.perf_counter() - start, 1e-6)
        print(f"\rEmbedding {done}/{len(queries)} ({100*done/len(queries):5.1f}%) {rate:5.1f} q/s", end="", flush=True)
    print()
    arr = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    return arr / np.maximum(norms, 1e-12)


def ir_metrics(retrieved_ids: list[str], target_ids: list[str]) -> dict[str, float]:
    target = set(target_ids)
    first_rank = next((r for r, cid in enumerate(retrieved_ids, start=1) if cid in target), 0)
    return {
        "hit@1": 1.0 if target and retrieved_ids and retrieved_ids[0] in target else 0.0,
        "hit@3": 1.0 if any(cid in target for cid in retrieved_ids[:3]) else 0.0,
        "hit@5": 1.0 if any(cid in target for cid in retrieved_ids[:5]) else 0.0,
        "mrr": 1.0 / first_rank if first_rank else 0.0,
    }


def mean_metrics(rows: list[dict[str, float]]) -> dict[str, float]:
    return {k: round(float(np.mean([r[k] for r in rows])), 4) for k in rows[0]} if rows else {}


def rrf_ranking(
    dense_ranked: list[int],
    sparse_ranked: list[int],
    k_rrf: int,
    weight_dense: float,
    weight_sparse: float,
    top_k: int,
) -> list[int]:
    scores: dict[int, float] = {}
    for rank, doc_idx in enumerate(dense_ranked, start=1):
        scores[doc_idx] = scores.get(doc_idx, 0.0) + weight_dense / (k_rrf + rank)
    for rank, doc_idx in enumerate(sparse_ranked, start=1):
        scores[doc_idx] = scores.get(doc_idx, 0.0) + weight_sparse / (k_rrf + rank)
    return sorted(scores, key=lambda did: scores[did], reverse=True)[:top_k]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Course retrieval sensitivity on 149 labeled IR queries.
    ir_samples = json.loads((GT / "ir_eval_dataset.json").read_text(encoding="utf-8"))
    course_retriever = get_course_retriever()
    course_retriever.load()
    courses = course_retriever.metadata["courses"]
    chunks = course_retriever.metadata["chunks"]
    bm25 = BM25Okapi(chunks)
    print(f"Loaded {len(ir_samples)} IR queries and {len(courses)} course chunks")
    query_vectors = embed_queries([s["question"] for s in ir_samples])

    dense_rankings: list[list[int]] = []
    sparse_rankings: list[list[int]] = []
    for i, vec in enumerate(query_vectors):
        hits = course_retriever.retrieve_by_vector(vec.reshape(1, -1), top_k=30)
        dense_rankings.append([hit["doc_idx"] for hit in hits])
        sparse = bm25.search(ir_samples[i]["question"], top_k=30)
        sparse_rankings.append([idx for idx, _ in sparse])
        if (i + 1) % 30 == 0 or i + 1 == len(ir_samples):
            print(f"\rRanking course {i + 1}/{len(ir_samples)}", end="", flush=True)
    print()

    def course_metrics(rrf_params: tuple[int, float, float]) -> dict[str, float]:
        k_rrf, wd, ws = rrf_params
        rows = []
        for sample, dense, sparse in zip(ir_samples, dense_rankings, sparse_rankings):
            dense_ids = [courses[d]["id"] for d in dense]
            sparse_ids = [courses[d]["id"] for d in sparse]
            if (k_rrf, wd, ws) == (0, 0.0, 0.0):
                rows.append(ir_metrics(dense_ids[:5], sample["target_course_ids"]))
            else:
                fused = rrf_ranking(dense, sparse, k_rrf, wd, ws, top_k=5)
                rows.append(ir_metrics([courses[d]["id"] for d in fused], sample["target_course_ids"]))
        return mean_metrics(rows)

    sparse_rows = [ir_metrics([courses[d]["id"] for d in sparse], s["target_course_ids"]) for s, sparse in zip(ir_samples, sparse_rankings)]
    course_sensitivity: list[dict[str, Any]] = [
        {"config": "dense_only", "k_rrf": 0, "weight_dense": 1.0, "weight_sparse": 0.0, **mean_metrics([ir_metrics([courses[d]["id"] for d in dense], s["target_course_ids"]) for s, dense in zip(ir_samples, dense_rankings)])},
        {"config": "bm25_only", "k_rrf": 0, "weight_dense": 0.0, "weight_sparse": 1.0, **mean_metrics(sparse_rows)},
    ]
    for k_rrf in K_RRF_GRID:
        course_sensitivity.append({"config": "rrf_k_sweep", "k_rrf": k_rrf, "weight_dense": 1.0, "weight_sparse": 1.0, **course_metrics((k_rrf, 1.0, 1.0))})
    for wd, ws in WEIGHT_GRID:
        course_sensitivity.append({"config": "rrf_weight_sweep", "k_rrf": 60, "weight_dense": wd, "weight_sparse": ws, **course_metrics((60, wd, ws))})
    production_course = course_metrics((60, 1.0, 1.0))
    best_k = max((x for x in course_sensitivity if x["config"] == "rrf_k_sweep"), key=lambda x: x["hit@3"])

    rng = np.random.default_rng(42)
    course_indices = np.arange(len(ir_samples))
    rng.shuffle(course_indices)
    course_folds = [np.sort(course_indices[i::5]) for i in range(5)]

    def course_hit3_vec(k_rrf: int, wd: float, ws: float) -> np.ndarray:
        values = []
        for sample, dense, sparse in zip(ir_samples, dense_rankings, sparse_rankings):
            fused = rrf_ranking(dense, sparse, k_rrf, wd, ws, top_k=5)
            values.append(ir_metrics([courses[d]["id"] for d in fused], sample["target_course_ids"])["hit@3"])
        return np.asarray(values, dtype=np.float64)

    k_vectors = {k: course_hit3_vec(k, 1.0, 1.0) for k in K_RRF_GRID}
    fold_k_selected = []
    fold_k_prod = []
    for val_idx in course_folds:
        train_idx = np.setdiff1d(np.arange(len(ir_samples)), val_idx)
        chosen = max(K_RRF_GRID, key=lambda k: float(k_vectors[k][train_idx].mean()))
        fold_k_selected.append(chosen)
        fold_k_prod.append(round(float(k_vectors[60][val_idx].mean()) * 100.0, 2))
    k_cv = {
        "selected_per_fold": fold_k_selected,
        "selected_validation_hit3_pct": round(float(np.mean([float(k_vectors[k][val].mean()) * 100.0 for k, val in zip(fold_k_selected, course_folds)])), 2),
        "production_validation_hit3_pct": round(float(np.mean(fold_k_prod)), 2),
    }

    # Regulation chunk cutoff sensitivity on 80 labeled regulation queries.
    reg_rows = [json.loads(line) for line in REG_TRACES.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(f"Loaded {len(reg_rows)} regulation retrieval queries")
    reg_retriever = get_regulation_retriever()
    reg_vectors = embed_queries([row["question"] for row in reg_rows])
    reg_retrievals: list[list[dict[str, Any]]] = []
    for i, vec in enumerate(reg_vectors):
        hits = reg_retriever.retrieve(reg_rows[i]["question"], top_k=10, query_vec=vec)
        reg_retrievals.append(hits)
        if (i + 1) % 30 == 0 or i + 1 == len(reg_rows):
            print(f"\rRanking regulation {i + 1}/{len(reg_rows)}", end="", flush=True)
    print()

    def reg_metrics(cutoff: float, top_k: int) -> dict[str, float]:
        rows = []
        for row, hits in zip(reg_rows, reg_retrievals):
            expected = set(row["expected_chunk_ids"])
            kept = [h for h in hits[:top_k] if h["score"] >= cutoff]
            covered_hit = 1.0 if any(h["regulation"]["id"] in expected for h in kept) else 0.0
            precise = sum(1 for h in kept if h["regulation"]["id"] in expected)
            rows.append(
                {
                    "hit@3": covered_hit,
                    "retained_chunks": float(len(kept)),
                    "relevant_retained": float(precise),
                }
            )
        return {
            "hit@3": round(float(np.mean([r["hit@3"] for r in rows]) * 100.0), 2),
            "retained_chunks": round(float(np.mean([r["retained_chunks"] for r in rows])), 2),
            "relevant_retained": round(float(np.mean([r["relevant_retained"] for r in rows])), 2),
        }

    reg_cutoff_sensitivity = [
        {"cutoff": float(c), "top_k": 3, **reg_metrics(float(c), 3)} for c in CUTOFF_GRID
    ]
    unthresholded = reg_metrics(0.0, 3)
    max_hit = unthresholded["hit@3"]
    eligible = [x for x in reg_cutoff_sensitivity if x["hit@3"] >= max_hit - 0.5]
    selected_cutoff = max(x["cutoff"] for x in eligible) if eligible else 0.0

    def reg_hit_vec(cutoff: float) -> np.ndarray:
        values = []
        for row, hits in zip(reg_rows, reg_retrievals):
            expected = set(row["expected_chunk_ids"])
            kept = [h for h in hits[:3] if h["score"] >= cutoff]
            values.append(1.0 if any(h["regulation"]["id"] in expected for h in kept) else 0.0)
        return np.asarray(values, dtype=np.float64)

    cutoff_vectors = {0.0: reg_hit_vec(0.0), **{float(c): reg_hit_vec(float(c)) for c in CUTOFF_GRID}}
    reg_rng = np.random.default_rng(42)
    reg_indices = np.arange(len(reg_rows))
    reg_rng.shuffle(reg_indices)
    reg_folds = [np.sort(reg_indices[i::5]) for i in range(5)]
    fold_cut_selected = []
    fold_cut_prod = []
    for val_idx in reg_folds:
        train_idx = np.setdiff1d(np.arange(len(reg_rows)), val_idx)
        base = float(np.mean([cutoff_vectors[0.0][train_idx].mean()]))
        eligible_fold = [c for c in CUTOFF_GRID if float(cutoff_vectors[float(c)][train_idx].mean()) >= base - 0.005]
        chosen = max(float(c) for c in eligible_fold) if eligible_fold else 0.0
        fold_cut_selected.append(chosen)
        fold_cut_prod.append(round(float(cutoff_vectors[0.45][val_idx].mean()) * 100.0, 2))
    cutoff_cv = {
        "selected_per_fold": fold_cut_selected,
        "selected_validation_hit3_pct": round(float(np.mean([float(cutoff_vectors[c][val].mean()) * 100.0 for c, val in zip(fold_cut_selected, reg_folds)])), 2),
        "production_validation_hit3_pct": round(float(np.mean(fold_cut_prod)), 2),
    }
    reg_topk_sensitivity = [
        {"cutoff": PRODUCTION["regulation_score_cutoff"], "top_k": k, **reg_metrics(PRODUCTION["regulation_score_cutoff"], k)}
        for k in (1, 2, 3, 4, 5)
    ]

    results = {
        "experiment": "exp-061_retriever_parameter_sensitivity",
        "embed_model": EMBED_MODEL,
        "course_dataset": {"path": "data/ground_truth/ir_eval_dataset.json", "n": len(ir_samples)},
        "regulation_dataset": {"path": str(REG_TRACES.relative_to(PROJECT_ROOT)), "n": len(reg_rows)},
        "production": PRODUCTION,
        "literature_standard": {
            "k_rrf": {"value": 60, "citation": "Cormack, Clarke & Buttcher (2009), SIGIR"},
            "weights": {"value": "1.0 / 1.0", "reason": "equal reciprocal-rank contribution"},
        },
        "course_production": production_course,
        "course_sensitivity": course_sensitivity,
        "best_rrf_k_by_hit3": best_k,
        "course_rrf_k_cv": k_cv,
        "regulation_unthresholded_top3": unthresholded,
        "regulation_selected_cutoff": selected_cutoff,
        "regulation_cutoff_cv": cutoff_cv,
        "regulation_cutoff_sensitivity": reg_cutoff_sensitivity,
        "regulation_topk_sensitivity": reg_topk_sensitivity,
    }
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["section", "config", "k_rrf", "weight_dense", "weight_sparse", "cutoff", "top_k", "hit@1", "hit@3", "hit@5", "mrr", "retained_chunks", "relevant_retained"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for item in course_sensitivity:
            writer.writerow({"section": "course", **{k: item.get(k, "") for k in fields if k != "section"}})
        for item in reg_cutoff_sensitivity:
            writer.writerow({"section": "regulation_cutoff", "cutoff": item["cutoff"], "top_k": item["top_k"], "hit@3": item["hit@3"], "retained_chunks": item["retained_chunks"], "relevant_retained": item["relevant_retained"]})
        for item in reg_topk_sensitivity:
            writer.writerow({"section": "regulation_topk", "cutoff": item["cutoff"], "top_k": item["top_k"], "hit@3": item["hit@3"], "retained_chunks": item["retained_chunks"], "relevant_retained": item["relevant_retained"]})
    trace_rows = []
    for sample, dense, sparse in zip(ir_samples, dense_rankings, sparse_rankings):
        fused = rrf_ranking(dense, sparse, 60, 1.0, 1.0, top_k=5)
        trace_rows.append(
            {
                "id": sample["id"],
                "question": sample["question"],
                "target_course_ids": sample["target_course_ids"],
                "dense_ids": [courses[d]["id"] for d in dense[:5]],
                "sparse_ids": [courses[d]["id"] for d in sparse[:5]],
                "rrf_ids": [courses[d]["id"] for d in fused],
            }
        )
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w", encoding="utf-8") as fh:
        for row in trace_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = f"""# Exp-061 - Sensitivitas Parameter Retriever

## Hipotesis

Parameter standar literatur (`k_rrf=60`, bobot dense/sparse 1.0) tetap kompetitif pada dataset IR 149 kueri, dan cutoff skor chunk regulasi 0.45 dapat dipertahankan atau diganti berdasarkan bukti retrieval 80 kueri regulasi.

## Setup

- Course IR: 149 kueri `ir_eval_dataset.json` (target course ids), embedding lokal `{EMBED_MODEL}`; dense FAISS top-30, BM25 top-30, RRF top-5; sensitivitas `k_rrf` {K_RRF_GRID} dan rasio bobot {WEIGHT_GRID}.
- Regulasi: 80 kueri dari trace CAG regulasi dengan `expected_chunk_ids`; retrieve top-10, cutoff grid 0.25–0.65 step 0.01, top-k 1–5; setiap chunk dicek keanggotaan di expected set.

## Hasil Course Retrieval

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Dense only | {course_sensitivity[0]['hit@1']:.4f} | {course_sensitivity[0]['hit@3']:.4f} | {course_sensitivity[0]['hit@5']:.4f} | {course_sensitivity[0]['mrr']:.4f} |
| BM25 only | {course_sensitivity[1]['hit@1']:.4f} | {course_sensitivity[1]['hit@3']:.4f} | {course_sensitivity[1]['hit@5']:.4f} | {course_sensitivity[1]['mrr']:.4f} |
| RRF k=60 w=1/1 (produksi) | {production_course['hit@1']:.4f} | {production_course['hit@3']:.4f} | {production_course['hit@5']:.4f} | {production_course['mrr']:.4f} |

`k_rrf` terbaik menurut Hit@3: {best_k['k_rrf']} ({best_k['hit@3']:.4f}). CV 5-fold: k terpilih per fold {k_cv['selected_per_fold']}, validation Hit@3 terpilih {k_cv['selected_validation_hit3_pct']}% vs produksi {k_cv['production_validation_hit3_pct']}%.

## Hasil Regulasi

Cutoff terpilih: **{selected_cutoff:.2f}** (produksi 0.45). Tanpa cutoff top-3 hit@3 {unthresholded['hit@3']}%, retained {unthresholded['retained_chunks']} chunk/kueri, relevant retained {unthresholded['relevant_retained']}.
Pada cutoff terpilih: {reg_metrics(selected_cutoff, 3)['hit@3']}% hit@3, {reg_metrics(selected_cutoff, 3)['retained_chunks']} chunk/kueri.
CV 5-fold: cutoff terpilih per fold {cutoff_cv['selected_per_fold']}, validation hit@3 terpilih {cutoff_cv['selected_validation_hit3_pct']}% vs produksi 0.45 {cutoff_cv['production_validation_hit3_pct']}%.
Top-k produksi (3) pada cutoff 0.45: hit@3 {next(x for x in reg_topk_sensitivity if x['top_k'] == 3)['hit@3']}%.

## Batas

Label relevansi chunk regulasi adalah `expected_chunk_ids` dari trace sebelumnya (bukan penilaian manusia); parameter course dievaluasi pada 149 kueri IR yang sama dengan eksperimen awal; reformulasi LLM tidak diuji.
"""
    (OUT_DIR / "benchmark_summary.md").write_text(summary, encoding="utf-8")
    (OUT_DIR / "README.md").write_text(
        f"""# Exp-061 - Sensitivitas Parameter Retriever

- Skrip: `scripts/evaluate_retriever_parameter_sensitivity.py`
- Test: `tests/test_retriever_parameter_sensitivity.py`
- Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`

```bash
uv run --env-file .env python scripts/evaluate_retriever_parameter_sensitivity.py
```
""",
        encoding="utf-8",
    )
    print(f"Course production: {production_course}")
    print(f"Best k_rrf: {best_k}, CV: {k_cv}")
    print(f"Reg cutoff selected: {selected_cutoff}, CV: {cutoff_cv}, at selected {reg_metrics(selected_cutoff, 3)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
