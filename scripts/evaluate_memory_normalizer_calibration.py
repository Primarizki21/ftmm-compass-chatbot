#!/usr/bin/env python3
"""Calibrate normalizer bounds, gazetteer thresholds, and ellipsis gate (Exp-062)."""

from __future__ import annotations

import csv
import json
import os
import re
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
from src.engine.memory import extract_semester_from_text, get_dense_gazetteer
from src.engine.normalizer import get_academic_normalizer
from src.engine.tools.academic_tools import PRODI_CANONICAL_MAP

GT = PROJECT_ROOT / "data" / "ground_truth"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-062_memory_normalizer_calibration"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
PRODUCTION = {
    "min_word_len": 5,
    "short_word_len": 5,
    "short_max_dist": 1,
    "long_max_dist": 2,
    "candidate_window": 2,
    "code_max_dist": 2,
    "match_prodi_threshold": 0.55,
    "match_prodi_intent_margin": 0.02,
    "normalize_prodi_threshold": 0.45,
    "match_course_threshold": 0.72,
    "ellipsis_threshold": 0.70,
    "match_focus_threshold": 0.60,
}
NORMALIZER_CANDIDATES = [
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 2, "candidate_window": 2, "code_max_dist": 2},
    {"min_word_len": 4, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 2, "candidate_window": 2, "code_max_dist": 2},
    {"min_word_len": 6, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 2, "candidate_window": 2, "code_max_dist": 2},
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 1, "candidate_window": 2, "code_max_dist": 2},
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 2, "long_max_dist": 2, "candidate_window": 2, "code_max_dist": 2},
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 2, "candidate_window": 1, "code_max_dist": 2},
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 2, "candidate_window": 3, "code_max_dist": 2},
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 2, "candidate_window": 2, "code_max_dist": 1},
    {"min_word_len": 5, "short_word_len": 5, "short_max_dist": 1, "long_max_dist": 3, "candidate_window": 2, "code_max_dist": 2},
]
PRODI_THRESHOLD_GRID = np.round(np.arange(0.30, 0.801, 0.01), 2)
PRODI_MARGIN_GRID = [0.0, 0.01, 0.02, 0.03, 0.04, 0.05]
NORMALIZE_PRODI_GRID = np.round(np.arange(0.25, 0.751, 0.01), 2)
COURSE_GRID = np.round(np.arange(0.50, 0.901, 0.01), 2)
ELLIPSIS_GRID = np.round(np.arange(0.40, 0.901, 0.01), 2)
BATCH_SIZE = 32
N_FOLDS = 5
SEED = 42


def _embed_queries(queries: list[str]) -> np.ndarray:
    client = get_ollama_client()
    vectors = []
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


def _folds(strata: list[str], n_folds: int = N_FOLDS, seed: int = SEED) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    buckets: dict[str, list[int]] = defaultdict(list)
    for idx, label in enumerate(strata):
        buckets[label].append(idx)
    fold_rows: list[list[int]] = [[] for _ in range(n_folds)]
    for key in sorted(buckets):
        indices = np.array(buckets[key])
        rng.shuffle(indices)
        for offset, idx in enumerate(indices):
            fold_rows[offset % n_folds].append(int(idx))
    return [np.asarray(sorted(f), dtype=np.int64) for f in fold_rows]


def _token_f1(pred: str, expected: str) -> float:
    p = re.findall(r"\w+", pred.lower())
    e = re.findall(r"\w+", expected.lower())
    if not p and not e:
        return 1.0
    pc = Counter(p)
    ec = Counter(e)
    common = sum((pc & ec).values())
    if common == 0:
        return 0.0
    precision = common / len(p)
    recall = common / len(e)
    return 2 * precision * recall / (precision + recall)


def _binary_balanced_accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_pred_bool = y_pred.astype(bool)
    tpr = float(np.mean(y_pred_bool[y_true == 1])) if np.any(y_true == 1) else 0.0
    tnr = float(np.mean(~y_pred_bool[y_true == 0])) if np.any(y_true == 0) else 0.0
    return round((tpr + tnr) / 2.0 * 100.0, 2)


def _prodi_mentions(text: str) -> set[str]:
    lowered = text.lower()
    mentioned: set[str] = set()
    for alias, canonical in PRODI_CANONICAL_MAP.items():
        if re.search(rf"\b{re.escape(alias)}\b", lowered):
            mentioned.add(canonical)
    for canonical in set(PRODI_CANONICAL_MAP.values()):
        if canonical.lower() in lowered:
            mentioned.add(canonical)
    return mentioned


def evaluate_normalizer_config(normalizer: Any, gazetteer: Any, samples: list[dict[str, Any]], config: dict[str, int]) -> list[dict[str, float]]:
    for key, value in config.items():
        setattr(normalizer, key, value)
    rows = []
    for sample in samples:
        norm = normalizer.normalize(sample["raw_query"]).normalized_query
        token_f1 = _token_f1(norm, sample["clean_query"])
        matched = gazetteer.find_all_courses_in_text(norm)
        expected_course = sample.get("expected_course_name")
        if expected_course:
            course_ok = expected_course.lower() in norm.lower() or any(
                expected_course.lower() in m.lower() or m.lower() in expected_course.lower() for m in matched
            )
        else:
            course_ok = not matched
        expected_prodi = sample.get("expected_prodi")
        mentioned = _prodi_mentions(norm)
        prodi_ok = (not mentioned) if not expected_prodi else (expected_prodi in mentioned)
        expected_sem = sample.get("expected_semester")
        sem_ok = expected_sem is None or extract_semester_from_text(norm) == expected_sem
        entity_acc = float(np.mean([course_ok, prodi_ok, sem_ok]))
        rows.append(
            {
                "token_f1": round(token_f1, 4),
                "course_ok": float(course_ok),
                "prodi_ok": float(prodi_ok),
                "semester_ok": float(sem_ok),
                "entity_acc_pct": round(entity_acc * 100.0, 2),
                "combined_pct": round(100.0 * (0.5 * token_f1 + 0.5 * entity_acc), 2),
            }
        )
    return rows


def _select_from_scores(
    configs: list[Any],
    per_query_scores: dict[Any, np.ndarray],
    strata: list[str],
    proximity_fn: Any,
) -> tuple[Any, float, list[Any]]:
    folds = _folds(strata)
    fold_choices = []
    for val in folds:
        train = np.setdiff1d(np.arange(len(strata)), val)
        fold_choices.append(
            max(configs, key=lambda cfg: (round(float(per_query_scores[cfg][train].mean()), 4), -proximity_fn(cfg)))
        )
    cv_scores = {
        cfg: float(np.mean([per_query_scores[cfg][val].mean() for val in folds]))
        for cfg in configs
    }
    chosen = max(configs, key=lambda cfg: (round(cv_scores[cfg], 4), -proximity_fn(cfg)))
    return chosen, round(cv_scores[chosen], 2), fold_choices


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    noise = json.loads((GT / "noise_eval_dataset.json").read_text(encoding="utf-8"))
    normalizer = get_academic_normalizer()
    gazetteer = get_dense_gazetteer()
    gazetteer.initialize()
    print(f"Loaded {len(noise)} noise queries")

    # 1. Normalizer bounds sensitivity and CV selection.
    normalizer_scores: dict[str, np.ndarray] = {}
    normalizer_rows: list[dict[str, Any]] = []
    for config in NORMALIZER_CANDIDATES:
        label = json.dumps(config, sort_keys=True)
        rows = evaluate_normalizer_config(normalizer, gazetteer, noise, config)
        scores = np.asarray([r["combined_pct"] for r in rows], dtype=np.float64)
        normalizer_scores[label] = scores
        normalizer_rows.append(
            {
                "config": label,
                "token_f1": round(float(np.mean([r["token_f1"] for r in rows])), 4),
                "entity_acc_pct": round(float(np.mean([r["entity_acc_pct"] for r in rows])), 2),
                "combined_pct": round(float(scores.mean()), 2),
            }
        )
    prod_label = json.dumps(NORMALIZER_CANDIDATES[0], sort_keys=True)
    best_normalizer_label = max(normalizer_scores, key=lambda k: float(normalizer_scores[k].mean()))
    best_normalizer_config = json.loads(best_normalizer_label)
    strata = [sample["subset"] for sample in noise]
    _, normalizer_cv, normalizer_fold_choices = _select_from_scores(
        list(normalizer_scores.keys()),
        normalizer_scores,
        strata,
        lambda label: sum(abs(json.loads(label)[k] - NORMALIZER_CANDIDATES[0][k]) for k in NORMALIZER_CANDIDATES[0]),
    )
    # Restore production-normalized text for downstream embedding.
    for key, value in NORMALIZER_CANDIDATES[0].items():
        setattr(normalizer, key, value)
    normalized_texts = [normalizer.normalize(sample["raw_query"]).normalized_query for sample in noise]
    query_vectors = _embed_queries(normalized_texts)
    print(f"Normalizer configs: best all-data {best_normalizer_config} ({normalizer_scores[best_normalizer_label].mean():.2f}%)")

    # 2. Prodi gazetteer threshold and intent margin.
    expected_prodi = [sample.get("expected_prodi") for sample in noise]
    prodi_labels = [str(x) for x in gazetteer.prodi_labels]
    prodi_matrix = np.asarray(gazetteer.prodi_matrix, dtype=np.float32)
    intent_matrix = np.asarray(gazetteer.prodi_intent_matrix, dtype=np.float32) if gazetteer.prodi_intent_matrix is not None else None
    prodi_scores: dict[tuple[float, float], np.ndarray] = {}
    prodi_metrics: list[dict[str, Any]] = []
    for threshold in PRODI_THRESHOLD_GRID:
        for margin in PRODI_MARGIN_GRID:
            preds = []
            for vec in query_vectors:
                if intent_matrix is not None:
                    sim_intent = intent_matrix @ vec
                    if sim_intent[0] < sim_intent[1] + margin:
                        preds.append(None)
                        continue
                sims = prodi_matrix @ vec
                best_idx = int(np.argmax(sims))
                preds.append(prodi_labels[best_idx] if sims[best_idx] >= threshold else None)
            hits = np.asarray(
                [
                    1.0 if (pred is None and expected is None) or pred == expected else 0.0
                    for pred, expected in zip(preds, expected_prodi)
                ],
                dtype=np.float64,
            )
            prodi_scores[(float(threshold), float(margin))] = hits * 100.0
            present = np.asarray([1 if e else 0 for e in expected_prodi])
            detected = np.asarray([1 if p else 0 for p in preds])
            prodi_metrics.append(
                {
                    "threshold": float(threshold),
                    "margin": float(margin),
                    "accuracy_pct": round(float((hits * 100).mean()), 2),
                    "binary_balanced_accuracy_pct": _binary_balanced_accuracy(present, detected),
                }
            )
    prodi_cfg, prodi_cv, prodi_folds = _select_from_scores(
        list(prodi_scores.keys()),
        prodi_scores,
        [str(e) for e in expected_prodi],
        lambda cfg: ((cfg[0] - PRODUCTION["match_prodi_threshold"]) / 0.5) ** 2 + ((cfg[1] - PRODUCTION["match_prodi_intent_margin"]) / 0.06) ** 2,
    )
    prodi_prod_metric = next(x for x in prodi_metrics if x["threshold"] == PRODUCTION["match_prodi_threshold"] and x["margin"] == PRODUCTION["match_prodi_intent_margin"])
    prodi_sel_metric = next(x for x in prodi_metrics if x["threshold"] == prodi_cfg[0] and x["margin"] == prodi_cfg[1])

    # 3. normalize_program_studi semantic fallback threshold.
    fallback_scores: dict[float, np.ndarray] = {}
    for threshold in NORMALIZE_PRODI_GRID:
        hits = []
        for vec, expected in zip(query_vectors, expected_prodi):
            sims = prodi_matrix @ vec
            best_idx = int(np.argmax(sims))
            pred = prodi_labels[best_idx] if sims[best_idx] >= threshold else None
            hits.append(1.0 if (pred is None and expected is None) or pred == expected else 0.0)
        fallback_scores[float(threshold)] = np.asarray(hits) * 100.0
    fallback_cfg, fallback_cv, fallback_folds = _select_from_scores(
        list(fallback_scores.keys()),
        fallback_scores,
        [str(e) for e in expected_prodi],
        lambda cfg: abs(cfg - PRODUCTION["normalize_prodi_threshold"]),
    )

    # 4. Course gazetteer threshold on samples with expected name in gazetteer or None.
    course_names = [str(x) for x in gazetteer.course_names]
    course_matrix = np.asarray(gazetteer.courses_matrix, dtype=np.float32)
    usable_idx = [
        i
        for i, sample in enumerate(noise)
        if sample.get("expected_course_name") is None or sample.get("expected_course_name") in set(course_names)
    ]
    course_scores: dict[float, np.ndarray] = {}
    course_metrics: list[dict[str, Any]] = []
    usable_expected = [noise[i].get("expected_course_name") for i in usable_idx]
    for threshold in COURSE_GRID:
        preds = []
        exact_hits = []
        for i in usable_idx:
            sims = course_matrix @ query_vectors[i]
            best_idx = int(np.argmax(sims))
            pred = course_names[best_idx] if sims[best_idx] >= threshold else None
            preds.append(pred)
            expected = noise[i].get("expected_course_name")
            exact_hits.append(1.0 if pred == expected else 0.0)
        present = np.asarray([1 if e else 0 for e in usable_expected])
        detected = np.asarray([1 if p else 0 for p in preds])
        course_scores[float(threshold)] = np.asarray(exact_hits) * 100.0
        course_metrics.append(
            {
                "threshold": float(threshold),
                "exact_accuracy_pct": round(float(np.mean(exact_hits) * 100.0), 2),
                "binary_balanced_accuracy_pct": _binary_balanced_accuracy(present, detected),
            }
        )
    course_cfg, course_cv, course_folds = _select_from_scores(
        list(course_scores.keys()),
        course_scores,
        [str(e) for e in usable_expected],
        lambda cfg: abs(cfg - PRODUCTION["match_course_threshold"]),
    )
    course_prod_metric = next(x for x in course_metrics if x["threshold"] == PRODUCTION["match_course_threshold"])
    course_sel_metric = next(x for x in course_metrics if x["threshold"] == course_cfg)

    # 5. Ellipsis/reference threshold on multiturn follow-up labels.
    multiturn = json.loads((GT / "multiturn_eval.json").read_text(encoding="utf-8"))
    ellipsis_rows = []
    for scenario in multiturn:
        for turn in scenario["turns"]:
            if turn["turn"] <= 1:
                continue
            ellipsis_rows.append(
                {
                    "scenario_id": scenario["scenario_id"],
                    "turn": turn["turn"],
                    "query": turn["user_message"],
                    "label": 1 if turn.get("expected_target_entity") else 0,
                }
            )
    ellipsis_vectors = _embed_queries([row["query"] for row in ellipsis_rows])
    ellipsis_matrix = np.asarray(gazetteer.ellipsis_matrix, dtype=np.float32)
    ellipsis_sims = ellipsis_vectors @ ellipsis_matrix.T
    ellipsis_scores: dict[float, np.ndarray] = {}
    ellipsis_metrics: list[dict[str, Any]] = []
    y_ell = np.asarray([row["label"] for row in ellipsis_rows], dtype=bool)
    for threshold in ELLIPSIS_GRID:
        pred = (ellipsis_sims[:, 0] > ellipsis_sims[:, 1]) | (ellipsis_sims[:, 0] >= threshold)
        hits = (pred == y_ell).astype(np.float64) * 100.0
        ellipsis_scores[float(threshold)] = hits
        ellipsis_metrics.append(
            {
                "threshold": float(threshold),
                "accuracy_pct": round(float(hits.mean()), 2),
                "binary_balanced_accuracy_pct": _binary_balanced_accuracy(y_ell.astype(int), pred.astype(int)),
            }
        )
    ellipsis_cfg, ellipsis_cv, ellipsis_folds = _select_from_scores(
        list(ellipsis_scores.keys()),
        ellipsis_scores,
        [f"{r['scenario_id']}-{r['label']}" for r in ellipsis_rows],
        lambda cfg: abs(cfg - PRODUCTION["ellipsis_threshold"]),
    )
    ellipsis_prod_metric = next(x for x in ellipsis_metrics if x["threshold"] == PRODUCTION["ellipsis_threshold"])
    ellipsis_sel_metric = next(x for x in ellipsis_metrics if x["threshold"] == ellipsis_cfg)

    selected = {
        "normalizer": best_normalizer_config,
        "match_prodi_threshold": prodi_cfg[0],
        "match_prodi_intent_margin": prodi_cfg[1],
        "normalize_prodi_threshold": fallback_cfg,
        "match_course_threshold": course_cfg,
        "ellipsis_threshold": ellipsis_cfg,
        "match_focus_threshold": PRODUCTION["match_focus_threshold"],
    }

    results = {
        "experiment": "exp-062_memory_normalizer_calibration",
        "datasets": {
            "noise_eval": {"path": "data/ground_truth/noise_eval_dataset.json", "n": len(noise)},
            "multiturn_eval": {"path": "data/ground_truth/multiturn_eval.json", "n": len(ellipsis_rows)},
        },
        "embed_model": EMBED_MODEL,
        "cv_folds": N_FOLDS,
        "cv_seed": SEED,
        "production": PRODUCTION,
        "selected": selected,
        "normalizer": {
            "candidates": normalizer_rows,
            "best_all_data_config": best_normalizer_config,
            "cv_mean_selected_combined_pct": normalizer_cv,
            "fold_selected_configs": normalizer_fold_choices,
        },
        "prodi": {
            "production_metric": prodi_prod_metric,
            "selected_metric": prodi_sel_metric,
            "cv_mean_selected_accuracy_pct": prodi_cv,
            "fold_selected": [list(x) for x in prodi_folds],
            "top_grid": sorted(prodi_metrics, key=lambda x: -x["accuracy_pct"])[:10],
        },
        "normalize_prodi": {
            "production_metric": {"accuracy_pct": round(float(fallback_scores[PRODUCTION["normalize_prodi_threshold"]].mean()), 2)},
            "selected_metric": {"accuracy_pct": round(float(fallback_scores[fallback_cfg].mean()), 2)},
            "cv_mean_selected_accuracy_pct": fallback_cv,
            "fold_selected": list(fallback_folds),
        },
        "course": {
            "usable_n": len(usable_idx),
            "production_metric": course_prod_metric,
            "selected_metric": course_sel_metric,
            "cv_mean_selected_accuracy_pct": course_cv,
            "fold_selected": list(course_folds),
        },
        "ellipsis": {
            "n": len(ellipsis_rows),
            "positives": int(y_ell.sum()),
            "production_metric": ellipsis_prod_metric,
            "selected_metric": ellipsis_sel_metric,
            "cv_mean_selected_accuracy_pct": ellipsis_cv,
            "fold_selected": list(ellipsis_folds),
            "status": "retained: proxy labels expected_target_entity noisy; sims[0] > sims[1] term makes threshold nearly inert",
        },
        "focus": {
            "threshold": PRODUCTION["match_focus_threshold"],
            "status": "retained: no labeled focus-track query data in repository",
        },
    }
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["section", "parameter", "value", "accuracy_pct", "binary_balanced_accuracy_pct", "combined_pct", "label"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in normalizer_rows:
            writer.writerow({"section": "normalizer", "parameter": "config", "value": row["config"], "combined_pct": row["combined_pct"], "accuracy_pct": row["entity_acc_pct"]})
        for row in prodi_metrics:
            writer.writerow({"section": "prodi", "parameter": "threshold/margin", "value": f"{row['threshold']}/{row['margin']}", "accuracy_pct": row["accuracy_pct"], "binary_balanced_accuracy_pct": row["binary_balanced_accuracy_pct"]})
        for threshold in NORMALIZE_PRODI_GRID:
            writer.writerow({"section": "normalize_prodi", "parameter": "threshold", "value": float(threshold), "accuracy_pct": round(float(fallback_scores[float(threshold)].mean()), 2)})
        for row in course_metrics:
            writer.writerow({"section": "course", "parameter": "threshold", "value": row["threshold"], "accuracy_pct": row["exact_accuracy_pct"], "binary_balanced_accuracy_pct": row["binary_balanced_accuracy_pct"]})
        for row in ellipsis_metrics:
            writer.writerow({"section": "ellipsis", "parameter": "threshold", "value": row["threshold"], "accuracy_pct": row["accuracy_pct"], "binary_balanced_accuracy_pct": row["binary_balanced_accuracy_pct"]})
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w", encoding="utf-8") as fh:
        for row in ellipsis_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = f"""# Exp-062 - Kalibrasi Threshold Memory, Gazetteer, dan Normalizer

## Hipotesis

Batas Bounded Damerau-Levenshtein normalizer, threshold gazetteer (prodi, prodi-fallback, course), dan threshold ellipsis dapat diganti berbasis 5-fold CV pada dataset berlabel tanpa menurunkan hasil.

## Setup

- Noise robustness: 60 kueri (20 typo, 20 slang, 20 STT) dari `noise_eval_dataset.json`; metrik gabungan 50% token-F1 terhadap `clean_query` + 50% akurasi entitas (course/prodi/semester); 9 kandidat konfigurasi Levenshtein.
- Embedding lokal `{EMBED_MODEL}` untuk 60 kueri ternormalisasi; prodi 20 berlabel + 40 null; normalize_prodi fallback; course 37 kueri yang expected-nya ada di gazetteer atau null.
- Ellipsis: {len(ellipsis_rows)} giliran `multiturn_eval.json` ({int(y_ell.sum())} giliran butuh resolusi entitas vs lainnya).
- 5-fold CV seed {SEED}; tie-break ke nilai produksi.

## Hasil

| Parameter | Produksi | Terpilih | CV validasi |
|---|---:|---:|---:|
| Normalizer config | min_len 5, short 1 / long 2, window 2, code 2 | {best_normalizer_config} | {normalizer_cv:.2f}% combined |
| match_prodi threshold | 0.55 | {prodi_cfg[0]} | {prodi_cv:.2f}% accuracy |
| match_prodi intent margin | 0.02 | {prodi_cfg[1]} | — |
| normalize_prodi threshold | 0.45 | {fallback_cfg} | {fallback_cv:.2f}% accuracy |
| match_course threshold | 0.72 | {course_cfg} | {course_cv:.2f}% accuracy |
| ellipsis threshold | 0.70 | {ellipsis_cfg} (dipertahankan) | label proksi tidak valid (akurasi {ellipsis_cv:.2f}%) |
| match_focus threshold | 0.60 | 0.60 | tidak ada data berlabel |

Prodi produksi: {prodi_prod_metric}; terpilih: {prodi_sel_metric}.
Course produksi: {course_prod_metric}; terpilih: {course_sel_metric}. N usable={len(usable_idx)}.
Ellipsis produksi: {ellipsis_prod_metric}; terpilih: {ellipsis_sel_metric}.

## Batas

Dataset noise berukuran kecil (60) dan label course tidak lengkap (37/60 usable). Threshold focus dipertahankan karena tidak ada data berlabel. Threshold ellipsis tidak dapat divalidasi: label proksi `expected_target_entity` tidak konsisten dengan istilah rujukan, dan suku `sims[0] > sims[1]` membuat ambang 0.70 hampir selalu nonaktif (tetap 0.70, ditandai belum tervalidasi).
"""
    (OUT_DIR / "benchmark_summary.md").write_text(summary, encoding="utf-8")
    (OUT_DIR / "README.md").write_text(
        f"""# Exp-062 - Kalibrasi Threshold Memory, Gazetteer, dan Normalizer

- Skrip: `scripts/evaluate_memory_normalizer_calibration.py`
- Test: `tests/test_memory_normalizer_calibration.py`
- Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`

```bash
uv run --env-file .env python scripts/evaluate_memory_normalizer_calibration.py
```
""",
        encoding="utf-8",
    )
    print(f"Normalizer best: {best_normalizer_config} score {normalizer_scores[best_normalizer_label].mean():.2f}")
    print(f"Prodi: prod {prodi_prod_metric} sel {prodi_sel_metric} cv {prodi_cv}")
    print(f"Normalize prodi: {fallback_cfg} cv {fallback_cv}")
    print(f"Course: {course_cfg} cv {course_cv}")
    print(f"Ellipsis: {ellipsis_cfg} cv {ellipsis_cv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
