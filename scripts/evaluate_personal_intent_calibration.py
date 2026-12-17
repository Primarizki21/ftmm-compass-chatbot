#!/usr/bin/env python3
"""Author-constructed personal intent benchmark and threshold calibration (Exp-063)."""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client
from src.engine.tools.personal_tools import (
    NON_PERSONAL_PROTOTYPES,
    PERSONAL_PROTOTYPES,
    PersonalIntentRouter,
)

OUT_DIR = PROJECT_ROOT / "docs" / "exp-063_personal_intent_calibration"
DATASET = OUT_DIR / "personal_intent_benchmark.json"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
CLASSES = list(PERSONAL_PROTOTYPES.keys())
LABEL_TO_IDX = {label: i for i, label in enumerate(CLASSES)}
LABEL_TO_IDX["NON_PERSONAL"] = len(CLASSES)
PRODUCTION = {"threshold": 0.72, "contrast_margin": 0.08, "margin_threshold": 0.02}
GRID = {
    "threshold": np.round(np.arange(0.50, 0.901, 0.01), 2),
    "contrast_margin": np.round(np.arange(0.00, 0.201, 0.01), 2),
    "margin_threshold": np.round(np.arange(0.00, 0.101, 0.01), 2),
}
N_FOLDS = 5
SEED = 42
BATCH_SIZE = 32


def _embed(client: Any, texts: list[str], label: str) -> np.ndarray:
    vectors = []
    start = time.perf_counter()
    for i in range(0, len(texts), BATCH_SIZE):
        resp = client.embed(model=EMBED_MODEL, input=texts[i : i + BATCH_SIZE], keep_alive=-1)
        vectors.extend(np.asarray(resp["embeddings"], dtype=np.float32))
        done = min(i + BATCH_SIZE, len(texts))
        rate = done / max(time.perf_counter() - start, 1e-6)
        print(f"\rEmbedding {label} {done}/{len(texts)} ({100*done/len(texts):5.1f}%) {rate:5.1f} q/s", end="", flush=True)
    print()
    arr = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    return arr / np.maximum(norms, 1e-12)


def _folds(y_idx: np.ndarray, n_folds: int = N_FOLDS, seed: int = SEED) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    buckets: dict[int, list[int]] = defaultdict(list)
    for idx, label in enumerate(y_idx):
        buckets[int(label)].append(idx)
    folds: list[list[int]] = [[] for _ in range(n_folds)]
    for label in sorted(buckets):
        indices = np.array(buckets[label])
        rng.shuffle(indices)
        for offset, idx in enumerate(indices):
            folds[offset % n_folds].append(int(idx))
    return [np.asarray(sorted(f), dtype=np.int64) for f in folds]


def _predict_idx(top_idx: np.ndarray, top_score: np.ndarray, second: np.ndarray, non_score: np.ndarray, params: dict[str, float]) -> np.ndarray:
    passed = (
        (top_score >= params["threshold"])
        & ((top_score - second) >= params["margin_threshold"])
        & ((top_score - non_score) >= params["contrast_margin"])
    )
    return np.where(passed, top_idx, -1)


def _metrics(y_idx: np.ndarray, pred_idx: np.ndarray) -> dict[str, Any]:
    non_idx = LABEL_TO_IDX["NON_PERSONAL"]
    correct = np.where(y_idx == non_idx, pred_idx == -1, pred_idx == y_idx)
    recalls = []
    per_class = {}
    for idx, label in enumerate(CLASSES + ["NON_PERSONAL"]):
        mask = y_idx == idx
        if not np.any(mask):
            continue
        if label == "NON_PERSONAL":
            recall = float(np.mean(pred_idx[mask] == -1) * 100.0)
        else:
            recall = float(np.mean(pred_idx[mask] == idx) * 100.0)
        recalls.append(recall)
        per_class[label] = round(recall, 2)
    non_personal_mask = y_idx == non_idx
    false_personal = int(np.sum(pred_idx[non_personal_mask] != -1))
    return {
        "n": int(len(y_idx)),
        "accuracy_pct": round(float(correct.mean() * 100.0), 2),
        "balanced_accuracy_pct": round(float(np.mean(recalls)), 2),
        "false_personal_pct": round(false_personal / max(int(non_personal_mask.sum()), 1) * 100.0, 2),
        "false_personal_count": false_personal,
        "per_class_recall_pct": per_class,
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    samples = json.loads(DATASET.read_text(encoding="utf-8"))
    queries = [str(item["query"]) for item in samples]
    y_idx = np.asarray([LABEL_TO_IDX[item["expected_intent"]] for item in samples], dtype=np.int64)
    print(f"Loaded {len(samples)} labeled personal-intent queries")

    client = get_ollama_client()
    query_vectors = _embed(client, queries, "queries")

    prototype_texts = [text for label in CLASSES for text in PERSONAL_PROTOTYPES[label]]
    prototype_labels = [label for label in CLASSES for _ in PERSONAL_PROTOTYPES[label]]
    proto_vectors = _embed(client, prototype_texts, "personal prototypes")
    non_vectors = _embed(client, list(NON_PERSONAL_PROTOTYPES), "non-personal prototypes")

    sims_by_class = {}
    for cls in CLASSES:
        idxs = [i for i, label in enumerate(prototype_labels) if label == cls]
        sims_by_class[cls] = query_vectors @ proto_vectors[idxs].T
    class_max = np.column_stack([sims_by_class[cls].max(axis=1) for cls in CLASSES])
    top_idx = class_max.argmax(axis=1)
    top_score = class_max[np.arange(len(samples)), top_idx]
    second = np.sort(class_max, axis=1)[:, -2]
    non_score = (query_vectors @ non_vectors.T).max(axis=1)

    folds = _folds(y_idx)
    best_key: tuple[float, float] | None = None
    selected = dict(PRODUCTION)
    for threshold in GRID["threshold"]:
        for contrast_margin in GRID["contrast_margin"]:
            for margin_threshold in GRID["margin_threshold"]:
                params = {
                    "threshold": float(threshold),
                    "contrast_margin": float(contrast_margin),
                    "margin_threshold": float(margin_threshold),
                }
                pred = _predict_idx(top_idx, top_score, second, non_score, params)
                non_mask = y_idx == LABEL_TO_IDX["NON_PERSONAL"]
                if any(int(np.sum(pred[fold][non_mask[fold]] != -1)) > 0 for fold in folds):
                    continue
                fold_scores = [
                    _metrics(y_idx[fold], pred[fold])["balanced_accuracy_pct"]
                    for fold in folds
                ]
                mean_score = float(np.mean(fold_scores))
                distance = (
                    ((params["threshold"] - PRODUCTION["threshold"]) / 0.40) ** 2
                    + ((params["contrast_margin"] - PRODUCTION["contrast_margin"]) / 0.20) ** 2
                    + ((params["margin_threshold"] - PRODUCTION["margin_threshold"]) / 0.10) ** 2
                )
                key = (round(mean_score, 4), -distance)
                if best_key is None or key > best_key:
                    best_key = key
                    selected = params
    if best_key is None:
        selected = dict(PRODUCTION)

    prod_pred = _predict_idx(top_idx, top_score, second, non_score, PRODUCTION)
    sel_pred = _predict_idx(top_idx, top_score, second, non_score, selected)
    prod_all = _metrics(y_idx, prod_pred)
    sel_all = _metrics(y_idx, sel_pred)
    fold_metrics = []
    for fold_i, fold in enumerate(folds):
        fold_metrics.append(
            {
                "fold": fold_i + 1,
                "production": _metrics(y_idx[fold], prod_pred[fold]),
                "selected": _metrics(y_idx[fold], sel_pred[fold]),
            }
        )

    # Leave-one-prototype-out audit under selected thresholds.
    baseline = sel_pred
    loo = []
    proto_counter = 0
    for cls in CLASSES:
        idxs = [i for i, label in enumerate(prototype_labels) if label == cls]
        for proto_i in idxs:
            class_matrix = []
            for other_cls in CLASSES:
                other_idxs = [i for i, label in enumerate(prototype_labels) if label == other_cls and i != proto_i]
                class_matrix.append((query_vectors @ proto_vectors[other_idxs].T).max(axis=1))
            class_matrix = np.column_stack(class_matrix)
            t_idx = class_matrix.argmax(axis=1)
            t_score = class_matrix[np.arange(len(samples)), t_idx]
            s_score = np.sort(class_matrix, axis=1)[:, -2]
            pred = _predict_idx(t_idx, t_score, s_score, non_score, selected)
            loo.append({"kind": "personal", "label": cls, "index": proto_i, "flips": int(np.sum(pred != baseline))})
    for non_i in range(non_vectors.shape[0]):
        reduced_non = np.delete(non_vectors, non_i, axis=0)
        n_score = (query_vectors @ reduced_non.T).max(axis=1)
        pred = _predict_idx(top_idx, top_score, second, n_score, selected)
        loo.append({"kind": "non_personal", "index": non_i, "flips": int(np.sum(pred != baseline))})
    max_flips = max(item["flips"] for item in loo)

    metrics_rows = []
    for name, params, metrics_all in (("production", PRODUCTION, prod_all), ("selected", selected, sel_all)):
        metrics_rows.append({"eval_type": "threshold_set", "split": "all", "name": name, "parameter": "", "value": "", **metrics_all})
        for fold in fold_metrics:
            metrics_rows.append({"eval_type": "threshold_set", "split": f"fold{fold['fold']}", "name": name, "parameter": "", "value": "", **fold[name]})
    for param_name in GRID:
        for value in GRID[param_name]:
            params = dict(selected)
            params[param_name] = float(value)
            pred = _predict_idx(top_idx, top_score, second, non_score, params)
            metrics_rows.append({"eval_type": "one_at_a_time", "split": "all", "name": "selected", "parameter": param_name, "value": float(value), **_metrics(y_idx, pred)})

    traces = []
    for i, sample in enumerate(samples):
        traces.append(
            {
                "id": sample["id"],
                "query": sample["query"],
                "expected_intent": sample["expected_intent"],
                "top_label": CLASSES[int(top_idx[i])],
                "top_score": round(float(top_score[i]), 6),
                "second_score": round(float(second[i]), 6),
                "non_personal_score": round(float(non_score[i]), 6),
                "production_prediction": CLASSES[int(prod_pred[i])] if prod_pred[i] >= 0 else None,
                "selected_prediction": CLASSES[int(sel_pred[i])] if sel_pred[i] >= 0 else None,
            }
        )

    results = {
        "experiment": "exp-063_personal_intent_calibration",
        "dataset": str(DATASET.relative_to(PROJECT_ROOT)),
        "dataset_note": "author-constructed labeled benchmark (4 personal intents x 20 + 40 non-personal academic queries)",
        "n": len(samples),
        "class_counts": {label: int(np.sum(y_idx == idx)) for idx, label in enumerate(CLASSES + ["NON_PERSONAL"])},
        "embed_model": EMBED_MODEL,
        "cv_folds": N_FOLDS,
        "cv_seed": SEED,
        "grid": {k: [float(x) for x in v] for k, v in GRID.items()},
        "production": PRODUCTION,
        "selected": selected,
        "production_all": prod_all,
        "selected_all": sel_all,
        "fold_metrics": fold_metrics,
        "prototype_audit": {
            "max_flips_single_prototype": max_flips,
            "prototypes": len(loo),
            "flipped": [x for x in loo if x["flips"] > 0],
        },
    }
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["eval_type", "split", "name", "parameter", "value", "n", "accuracy_pct", "balanced_accuracy_pct", "false_personal_pct", "false_personal_count"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in metrics_rows:
            writer.writerow({k: row.get(k, "") for k in fields})
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w", encoding="utf-8") as fh:
        for row in traces:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    summary = f"""# Exp-063 - Kalibrasi Ambang Router Personal

## Hipotesis

Threshold router personal (`threshold`, `contrast_margin`, `margin_threshold`) dapat dipilih ulang lewat 5-fold stratified CV pada dataset kueri personal vs non-personal tanpa false personal pada kueri non-personal.

## Setup

- Dataset berlabel buatan penulis: {len(samples)} kueri = 4 intent personal x 20 (sks_summary, weekly_schedule, polling_votes, active_plan) + 40 kueri akademik non-personal; ditrack di `docs/exp-063_personal_intent_calibration/personal_intent_benchmark.json`.
- Embedding lokal `{EMBED_MODEL}`; prototipe personal (28) dan non-personal (15) dari kode; skor cosine top-1/kedua/contrast.
- Grid threshold 0.50-0.90 (step 0.01), contrast_margin 0.00-0.20 (step 0.01), margin_threshold 0.00-0.10 (step 0.01); kandidat wajib nol false personal di setiap fold; objektif mean balanced accuracy; tie-break ke titik produksi.
- Audit prototipe: leave-one-prototype-out terhadap keputusan terpilih.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
| threshold | {PRODUCTION['threshold']:.2f} | {selected['threshold']:.2f} |
| contrast_margin | {PRODUCTION['contrast_margin']:.2f} | {selected['contrast_margin']:.2f} |
| margin_threshold | {PRODUCTION['margin_threshold']:.2f} | {selected['margin_threshold']:.2f} |

## Metrik (semua {len(samples)} kueri)

| Set | Accuracy | Balanced Acc | False personal |
|---|---:|---:|---:|
| Produksi | {prod_all['accuracy_pct']}% | {prod_all['balanced_accuracy_pct']}% | {prod_all['false_personal_count']} ({prod_all['false_personal_pct']}%) |
| Terpilih | {sel_all['accuracy_pct']}% | {sel_all['balanced_accuracy_pct']}% | {sel_all['false_personal_count']} ({sel_all['false_personal_pct']}%) |

CV balanced accuracy validasi per fold: terpilih {min(f['selected']['balanced_accuracy_pct'] for f in fold_metrics):.2f}%-{max(f['selected']['balanced_accuracy_pct'] for f in fold_metrics):.2f}% vs produksi {min(f['production']['balanced_accuracy_pct'] for f in fold_metrics):.2f}%-{max(f['production']['balanced_accuracy_pct'] for f in fold_metrics):.2f}%. Leave-one-prototype-out maksimum mengubah {max_flips} dari {len(samples)} keputusan.

## Batas

Dataset adalah buatan penulis (parafrase, bukan log mahasiswa nyata); threshold dan prototipe bisa bias terhadap gaya penulisan pembuat; evaluasi ini mengukur konsistensi pemilihan threshold, bukan transfer ke distribusi nyata.
"""
    (OUT_DIR / "benchmark_summary.md").write_text(summary, encoding="utf-8")
    (OUT_DIR / "README.md").write_text(
        f"""# Exp-063 - Kalibrasi Ambang Router Personal

- Skrip: `scripts/evaluate_personal_intent_calibration.py`
- Test: `tests/test_personal_intent_calibration.py`
- Dataset: `docs/exp-063_personal_intent_calibration/personal_intent_benchmark.json`
- Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`, `personal_intent_benchmark.json`

```bash
uv run --env-file .env python scripts/evaluate_personal_intent_calibration.py
```
""",
        encoding="utf-8",
    )
    print(f"Selected: {selected}")
    print(f"Production: {prod_all}")
    print(f"Selected: {sel_all}")
    print(f"Max prototype LOO flips: {max_flips}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
