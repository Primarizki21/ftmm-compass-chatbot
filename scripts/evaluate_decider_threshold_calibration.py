#!/usr/bin/env python3
"""Calibrate centroid-decider ambiguity thresholds and reroute probe (Exp-060)."""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client
from src.engine.decider import CENTROIDS_PATH, DEFAULT_EMBED_MODEL
from src.knowledge.regulation_retriever import get_regulation_retriever

ROUTE_TRACES = PROJECT_ROOT / "docs" / "exp-033_jev_router_full_benchmark" / "benchmark_raw_traces.jsonl"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-060_decider_threshold_calibration"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", DEFAULT_EMBED_MODEL)
CATEGORIES = [
    "CHAT_ONLY",
    "PREREQUISITE",
    "SKS_CALCULATION",
    "DEGREE_PLANNING",
    "COURSE_DISCOVERY",
    "REGULATION_SOP",
]
PRODUCTION = {"min_confidence": 0.35, "margin_threshold": 0.012, "score_cap": 0.60, "probe_score_min": 0.55}
GRID = {
    "min_confidence": np.round(np.arange(0.20, 0.451, 0.01), 2),
    "margin_threshold": np.round(np.arange(0.0, 0.031, 0.005), 3),
    "score_cap": np.round(np.arange(0.45, 0.801, 0.05), 2),
}
PROBE_GRID = np.round(np.arange(0.30, 0.801, 0.01), 2)
N_FOLDS = 5
SEED = 42
PROFILE_TOPICS = ("profil_staf", "program_studi")


def load_queries() -> list[dict[str, Any]]:
    seen: set[str] = set()
    rows: list[dict[str, Any]] = []
    for line in ROUTE_TRACES.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        key = " ".join(str(item["query"]).lower().split())
        if key in seen:
            continue
        seen.add(key)
        rows.append(
            {
                "id": item["id"],
                "query": item["query"],
                "expected": item["expected"],
                "jev_predicted": item.get("predicted"),
                "source": item.get("source"),
            }
        )
    return rows


def embed_queries(queries: list[str]) -> np.ndarray:
    client = get_ollama_client()
    batch = 32
    vectors: list[np.ndarray] = []
    start = time.perf_counter()
    for i in range(0, len(queries), batch):
        resp = client.embed(model=EMBED_MODEL, input=queries[i : i + batch], keep_alive=-1)
        vectors.extend(np.asarray(resp["embeddings"], dtype=np.float32))
        done = min(i + batch, len(queries))
        rate = done / max(time.perf_counter() - start, 1e-6)
        print(f"\rEmbedding {done}/{len(queries)} ({100*done/len(queries):5.1f}%) {rate:5.1f} q/s", end="", flush=True)
    print()
    arr = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    return arr / np.maximum(norms, 1e-12)


def centroid_scores(query_vectors: np.ndarray, centroids_path: Path) -> tuple[np.ndarray, np.ndarray]:
    data = np.load(centroids_path)
    centroids = np.asarray(data["centroids"], dtype=np.float32)
    exemplars = np.asarray(data["exemplars"], dtype=np.float32)
    cat_indices = np.asarray(data["exemplar_cat_indices"], dtype=np.int32)
    c_sims = query_vectors @ centroids.T
    e_sims = query_vectors @ exemplars.T
    similarities = np.zeros((len(query_vectors), len(CATEGORIES)), dtype=np.float32)
    for idx in range(len(CATEGORIES)):
        mask = cat_indices == idx
        max_ex = e_sims[:, mask].max(axis=1) if np.any(mask) else np.zeros(len(query_vectors), dtype=np.float32)
        similarities[:, idx] = np.maximum(c_sims[:, idx], max_ex)
    best_idx = similarities.argmax(axis=1)
    second_idx = np.argsort(similarities, axis=1)[:, -2]
    best = similarities[np.arange(len(query_vectors)), best_idx]
    second = similarities[np.arange(len(query_vectors)), second_idx]
    return similarities, np.column_stack([best, best - second, best_idx])


def predict_routes(
    best: np.ndarray,
    margin: np.ndarray,
    best_idx: np.ndarray,
    params: dict[str, float],
) -> np.ndarray:
    ambiguous = (best < params["min_confidence"]) | (
        (margin < params["margin_threshold"]) & (best < params["score_cap"])
    )
    output = []
    for i in range(len(best)):
        output.append("FALLBACK_ALL" if ambiguous[i] else CATEGORIES[int(best_idx[i])])
    return np.asarray(output, dtype=object)


def metrics(expected: np.ndarray, predicted: np.ndarray) -> dict[str, Any]:
    exact = predicted == expected
    per_class = {}
    recalls = []
    for category in CATEGORIES:
        mask = expected == category
        if not np.any(mask):
            continue
        recall = float(np.mean(predicted[mask] == category) * 100.0)
        per_class[category] = round(recall, 2)
        recalls.append(recall)
    return {
        "n": int(len(expected)),
        "accuracy_pct": round(float(exact.mean() * 100.0), 2),
        "balanced_accuracy_pct": round(float(np.mean(recalls)), 2),
        "fallback_rate_pct": round(float(np.mean(predicted == "FALLBACK_ALL") * 100.0), 2),
        "per_class_recall_pct": per_class,
    }


def stratified_folds(expected: np.ndarray) -> list[np.ndarray]:
    rng = np.random.default_rng(SEED)
    buckets: dict[str, list[int]] = defaultdict(list)
    for idx, label in enumerate(expected):
        buckets[str(label)].append(idx)
    folds: list[list[int]] = [[] for _ in range(N_FOLDS)]
    for category in sorted(buckets):
        indices = np.array(buckets[category])
        rng.shuffle(indices)
        for offset, idx in enumerate(indices):
            folds[offset % N_FOLDS].append(int(idx))
    return [np.asarray(sorted(f), dtype=np.int64) for f in folds]


def _distance(params: dict[str, float]) -> float:
    return (
        ((params["min_confidence"] - PRODUCTION["min_confidence"]) / 0.25) ** 2
        + ((params["margin_threshold"] - PRODUCTION["margin_threshold"]) / 0.03) ** 2
        + ((params["score_cap"] - PRODUCTION["score_cap"]) / 0.35) ** 2
    )


def select_params(best: np.ndarray, margin: np.ndarray, best_idx: np.ndarray, expected: np.ndarray, folds: list[np.ndarray]) -> tuple[dict[str, float], float]:
    best_key: tuple[float, float] | None = None
    best_params = dict({k: PRODUCTION[k] for k in ("min_confidence", "margin_threshold", "score_cap")})
    best_score = -1.0
    for min_conf in GRID["min_confidence"]:
        for margin_thr in GRID["margin_threshold"]:
            for score_cap in GRID["score_cap"]:
                params = {
                    "min_confidence": float(min_conf),
                    "margin_threshold": float(margin_thr),
                    "score_cap": float(score_cap),
                }
                pred = predict_routes(best, margin, best_idx, params)
                fold_scores = [
                    metrics(expected[fold], pred[fold])["balanced_accuracy_pct"]
                    for fold in folds
                ]
                mean_score = float(np.mean(fold_scores))
                key = (round(mean_score, 6), -_distance(params))
                if best_key is None or key > best_key:
                    best_key = key
                    best_score = mean_score
                    best_params = params
    return best_params, best_score


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_queries()
    print(f"Loaded {len(rows)} unique route-labeled queries")
    print("Expected classes:", dict(sorted(Counter(r["expected"] for r in rows).items())))
    vectors = embed_queries([r["query"] for r in rows])
    _, stats = centroid_scores(vectors, CENTROIDS_PATH)
    best, margin, best_idx = stats[:, 0], stats[:, 1], stats[:, 2]

    retriever = get_regulation_retriever()
    probe_scores = []
    probe_topics = []
    for i, row in enumerate(rows):
        hits = retriever.retrieve(row["query"], top_k=1, query_vec=vectors[i])
        if hits:
            probe_scores.append(float(hits[0]["score"]))
            probe_topics.append(str((hits[0].get("regulation") or {}).get("topic") or ""))
        else:
            probe_scores.append(0.0)
            probe_topics.append("")
        if (i + 1) % 50 == 0 or i + 1 == len(rows):
            print(f"\rProbe retrieval {i + 1}/{len(rows)}", end="", flush=True)
    print()
    probe_scores_arr = np.asarray(probe_scores, dtype=np.float32)
    probe_topics_arr = np.asarray(probe_topics, dtype=object)

    expected = np.asarray([r["expected"] for r in rows], dtype=object)
    jev_pred = np.asarray([r["jev_predicted"] for r in rows], dtype=object)
    folds = stratified_folds(expected)
    selected, cv_balanced = select_params(best, margin, best_idx, expected, folds)
    print(f"Selected decider params: {selected} (CV balanced accuracy {cv_balanced:.2f}%)")

    metrics_rows: list[dict[str, Any]] = []
    comparisons: dict[str, Any] = {}
    for name, params in (("production", {k: PRODUCTION[k] for k in ("min_confidence", "margin_threshold", "score_cap")}), ("selected", selected)):
        pred = predict_routes(best, margin, best_idx, params)
        for split, indices in (("all", np.arange(len(rows))),) + tuple((f"fold{i + 1}", f) for i, f in enumerate(folds)):
            m = metrics(expected[indices], pred[indices])
            comparisons[f"{name}_{split}"] = m
            metrics_rows.append({"eval_type": "decider", "set": name, "split": split, "parameter": "", "value": "", **m})

    probe_sensitivity = []
    for threshold in PROBE_GRID:
        rerouted = jev_pred.copy()
        trigger = (
            np.isin(jev_pred, ["CHAT_ONLY", "SKS_CALCULATION"])
            & np.isin(probe_topics_arr, PROFILE_TOPICS)
            & (probe_scores_arr >= threshold)
        )
        rerouted[trigger] = "REGULATION_SOP"
        fold_scores = [
            metrics(expected[fold], rerouted[fold])["balanced_accuracy_pct"]
            for fold in folds
        ]
        m = metrics(expected, rerouted)
        probe_sensitivity.append(
            {
                "threshold": float(threshold),
                "triggers": int(trigger.sum()),
                "triggered_correct": int(np.sum(trigger & (expected == "REGULATION_SOP"))),
                "mean_fold_balanced_accuracy_pct": round(float(np.mean(fold_scores)), 3),
                **m,
            }
        )
    baseline_probe = next(x for x in probe_sensitivity if abs(x["threshold"] - PRODUCTION["probe_score_min"]) < 1e-9)
    probe_candidates = [
        x
        for x in probe_sensitivity
        if x["mean_fold_balanced_accuracy_pct"] >= baseline_probe["mean_fold_balanced_accuracy_pct"]
        and x["accuracy_pct"] >= baseline_probe["accuracy_pct"]
    ]
    probe_selected = min(
        probe_candidates,
        key=lambda x: abs(x["threshold"] - PRODUCTION["probe_score_min"]),
    )
    selected["probe_score_min"] = float(probe_selected["threshold"])

    for item in probe_sensitivity:
        metrics_rows.append(
            {
                "eval_type": "probe",
                "set": "selected",
                "split": "all",
                "parameter": "probe_score_min",
                "value": item["threshold"],
                "n": len(rows),
                "accuracy_pct": item["accuracy_pct"],
                "balanced_accuracy_pct": item["balanced_accuracy_pct"],
                "fallback_rate_pct": item["fallback_rate_pct"],
            }
        )

    selected_decider_pred = predict_routes(best, margin, best_idx, selected)
    rerouted_selected = jev_pred.copy()
    trigger_sel = (
        np.isin(jev_pred, ["CHAT_ONLY", "SKS_CALCULATION"])
        & np.isin(probe_topics_arr, PROFILE_TOPICS)
        & (probe_scores_arr >= selected["probe_score_min"])
    )
    rerouted_selected[trigger_sel] = "REGULATION_SOP"

    traces = []
    for i, row in enumerate(rows):
        traces.append(
            {
                **row,
                "best_score": round(float(best[i]), 6),
                "margin": round(float(margin[i]), 6),
                "centroid_route": CATEGORIES[int(best_idx[i])],
                "production_centroid_decision": predict_routes(best[i : i + 1], margin[i : i + 1], best_idx[i : i + 1], {k: PRODUCTION[k] for k in ("min_confidence", "margin_threshold", "score_cap")})[0],
                "selected_centroid_decision": selected_decider_pred[i],
                "probe_top1_score": round(float(probe_scores_arr[i]), 6),
                "probe_top1_topic": probe_topics_arr[i],
                "probe_trigger": bool(trigger_sel[i]),
                "jev_with_probe_route": rerouted_selected[i],
            }
        )

    results = {
        "experiment": "exp-060_decider_threshold_calibration",
        "dataset": str(ROUTE_TRACES.relative_to(PROJECT_ROOT)),
        "n": len(rows),
        "embed_model": EMBED_MODEL,
        "cv_folds": N_FOLDS,
        "cv_seed": SEED,
        "grid": {k: [float(x) for x in v] for k, v in GRID.items()},
        "probe_grid": {"min": float(PROBE_GRID.min()), "max": float(PROBE_GRID.max()), "step": 0.01},
        "production": PRODUCTION,
        "selected": selected,
        "comparisons": comparisons,
        "probe": {
            "baseline_at_production": baseline_probe,
            "selected": probe_selected,
            "triggered_ids": [rows[i]["id"] for i in range(len(rows)) if trigger_sel[i]],
            "sensitivity": probe_sensitivity,
        },
    }
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w", encoding="utf-8") as fh:
        for row in traces:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    csv_fields = ["eval_type", "set", "split", "parameter", "value", "n", "accuracy_pct", "balanced_accuracy_pct", "fallback_rate_pct"]
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=csv_fields)
        writer.writeheader()
        for row in metrics_rows:
            writer.writerow({k: row.get(k, "") for k in csv_fields})
    summary = f"""# Exp-060 - Kalibrasi Ambang Decider Centroid dan Probe Reroute

## Hipotesis

Ambang ambiguity guard centroid (`min_confidence`, `margin_threshold`, `score_cap`) dan probe reroute (`probe_score_min`) dapat dipilih ulang lewat 5-fold stratified CV pada data berlabel rute tanpa menurunkan akurasi rute.

## Setup

- {len(rows)} kueri unik berlabel 6 kelas dari trace evaluasi router (449 GT_MASTER + 60 probe awal + 32 SOP prototipe); deduplikasi teks kueri.
- Embedding lokal `{EMBED_MODEL}`; skor memakai `data/decider_centroids.npz` (centroid + exemplar per kelas) yang beku.
- Decider grid: min_confidence 0.20-0.45 (step 0.01), margin_threshold 0.00-0.03 (step 0.005), score_cap 0.45-0.80 (step 0.05); 5-fold stratified CV seed {SEED}; objektif mean balanced accuracy, tie-break ke titik produksi.
- Probe reroute: diterapkan saat rute Jev `CHAT_ONLY`/`SKS_CALCULATION` dan top-1 regulasi bertopik `profil_staf`/`program_studi`; grid skor 0.30-0.80.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
| min_confidence | {PRODUCTION['min_confidence']} | {selected['min_confidence']} |
| margin_threshold | {PRODUCTION['margin_threshold']} | {selected['margin_threshold']} |
| score_cap | {PRODUCTION['score_cap']} | {selected['score_cap']} |
| probe_score_min | {PRODUCTION['probe_score_min']} | {selected['probe_score_min']} |

## Metrik Decider (semua {len(rows)} kueri)

| Set | Accuracy | Balanced Acc | Fallback rate |
|---|---:|---:|---:|
| Produksi | {comparisons['production_all']['accuracy_pct']}% | {comparisons['production_all']['balanced_accuracy_pct']}% | {comparisons['production_all']['fallback_rate_pct']}% |
| Terpilih | {comparisons['selected_all']['accuracy_pct']}% | {comparisons['selected_all']['balanced_accuracy_pct']}% | {comparisons['selected_all']['fallback_rate_pct']}% |

CV balanced accuracy validasi: terpilih {min(comparisons[f'selected_fold{i+1}']['balanced_accuracy_pct'] for i in range(N_FOLDS)):.2f}%-{max(comparisons[f'selected_fold{i+1}']['balanced_accuracy_pct'] for i in range(N_FOLDS)):.2f}% vs produksi {min(comparisons[f'production_fold{i+1}']['balanced_accuracy_pct'] for i in range(N_FOLDS)):.2f}%-{max(comparisons[f'production_fold{i+1}']['balanced_accuracy_pct'] for i in range(N_FOLDS)):.2f}%.
Probe reroute: baseline {baseline_probe['accuracy_pct']}% accuracy ({baseline_probe['triggers']} trigger), terpilih {probe_selected['accuracy_pct']}% ({probe_selected['triggers']} trigger, ids {results['probe']['triggered_ids']}).

## Batas

Centroid dan exemplar tidak diluatih ulang; probe hanya punya sedikit kueri `profil_staf`/`program_studi` di luar koleksi evaluasi (terutama rute Jev), sehingga ambang probe ditopang oleh kasus yang memicu aturan, bukan distribusi luas.
"""
    (OUT_DIR / "benchmark_summary.md").write_text(summary, encoding="utf-8")
    (OUT_DIR / "README.md").write_text(
        f"""# Exp-060 - Kalibrasi Ambang Decider Centroid dan Probe Reroute

- Skrip: `scripts/evaluate_decider_threshold_calibration.py`
- Test: `tests/test_decider_threshold_calibration.py`
- Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`

```bash
uv run --env-file .env python scripts/evaluate_decider_threshold_calibration.py
```
""",
        encoding="utf-8",
    )
    print(f"Selected probe: {selected['probe_score_min']} (triggers {int(trigger_sel.sum())})")
    print(f"Decider production: {comparisons['production_all']}")
    print(f"Decider selected: {comparisons['selected_all']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
