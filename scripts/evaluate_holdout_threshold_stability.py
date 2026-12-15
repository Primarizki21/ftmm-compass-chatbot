#!/usr/bin/env python3
"""Holdout stability of the retrieval-fallback thresholds (Exp-050).

The 449-item corpus was used to calibrate the fallback thresholds, so the
reported 99.78% routing accuracy is in-sample. This experiment holds out one
stratum at a time, re-selects the three thresholds on the remaining items, and
measures the held-out accuracy against the frozen production thresholds.

Folds:
  - five leave-one-programme-out folds over the 369 syllabus items;
  - twenty stratified 40/40 splits of the 80 regulation and procedure items.
"""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client
from src.engine.decider import DecisionCategory  # noqa: F401  (documents the routing space)
from src.engine.fallback_router import route_with_retrieval

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
CATALOG_PATH = PROJECT_ROOT / "data" / "courses_catalog.json"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-050_holdout_threshold_stability"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
REGULATION_REPEATS = 20
SEED = 42

PRODUCTION = {"course_min": 0.55, "reg_min": 0.38, "margin": 0.03}
GRID = {
    "course_min": np.round(np.arange(0.45, 0.651, 0.01), 2),
    "reg_min": np.round(np.arange(0.30, 0.451, 0.01), 2),
    "margin": np.round(np.arange(0.0, 0.051, 0.01), 2),
}

ScoreFn = Callable[[str], tuple[float, float]]


def expected_label(source_type: str) -> str:
    normalized = (source_type or "").lower()
    return "REGULATION_SOP" if "regulasi" in normalized or "sop" in normalized else "COURSE_DISCOVERY"


def decide(course: float, regulation: float, params: dict[str, float]) -> str:
    if course >= params["course_min"] and course > regulation + params["margin"]:
        return "COURSE_DISCOVERY"
    if regulation >= params["reg_min"] and regulation > course:
        return "REGULATION_SOP"
    return "FALLBACK_ALL"


def _arrays(rows: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    course = np.asarray([row["retrieval_course"] for row in rows], dtype=np.float64)
    regulation = np.asarray([row["retrieval_regulation"] for row in rows], dtype=np.float64)
    is_course = np.asarray([row["expected"] == "COURSE_DISCOVERY" for row in rows], dtype=bool)
    return course, regulation, is_course


def evaluate_thresholds(rows: list[dict[str, Any]], params: dict[str, float]) -> dict[str, float]:
    course, regulation, is_course = _arrays(rows)
    course_branch = (course >= params["course_min"]) & (course > regulation + params["margin"])
    regulation_branch = (~course_branch) & (regulation >= params["reg_min"]) & (regulation > course)
    abstain = ~(course_branch | regulation_branch)
    correct = (course_branch & is_course) | (regulation_branch & ~is_course)
    return {
        "n": float(len(rows)),
        "accuracy_pct": float(correct.mean() * 100.0),
        "course_recall_pct": float(course_branch[is_course].mean() * 100.0) if is_course.any() else 0.0,
        "regulation_recall_pct": float(regulation_branch[~is_course].mean() * 100.0) if (~is_course).any() else 0.0,
        "abstain_pct": float(abstain.mean() * 100.0),
    }


def select_thresholds(
    rows: list[dict[str, Any]],
    grid: dict[str, np.ndarray] = GRID,
    production: dict[str, float] = PRODUCTION,
) -> tuple[dict[str, float], float]:
    course, regulation, is_course = _arrays(rows)
    best_key: tuple[float, float] | None = None
    best_params: dict[str, float] = dict(production)
    best_accuracy = -1.0
    for course_min in grid["course_min"]:
        for reg_min in grid["reg_min"]:
            for margin in grid["margin"]:
                course_branch = (course >= course_min) & (course > regulation + margin)
                regulation_branch = (~course_branch) & (regulation >= reg_min) & (regulation > course)
                accuracy = float(((course_branch & is_course) | (regulation_branch & ~is_course)).mean())
                distance = (
                    (float(course_min) - production["course_min"]) ** 2
                    + (float(reg_min) - production["reg_min"]) ** 2
                    + (float(margin) - production["margin"]) ** 2
                )
                key = (accuracy, -distance)
                if best_key is None or key > best_key:
                    best_key = key
                    best_accuracy = accuracy
                    best_params = {
                        "course_min": float(course_min),
                        "reg_min": float(reg_min),
                        "margin": float(margin),
                    }
    return best_params, best_accuracy


def prodi_folds(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_prodi: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_prodi[row["program_studi"]].append(row)
    folds = []
    for prodi in sorted(by_prodi):
        test = by_prodi[prodi]
        test_ids = {row["id"] for row in test}
        folds.append(
            {
                "name": f"holdout_prodi:{prodi}",
                "test": test,
                "calibration": [row for row in rows if row["id"] not in test_ids],
            }
        )
    return folds


def regulation_folds(rows: list[dict[str, Any]], repeats: int = REGULATION_REPEATS, seed: int = SEED) -> list[dict[str, Any]]:
    rng = np.random.default_rng(seed)
    by_type: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_type[row["source_type"]].append(row)
    folds = []
    for repeat in range(repeats):
        test: list[dict[str, Any]] = []
        for source_type in sorted(by_type):
            items = by_type[source_type]
            order = rng.permutation(len(items))
            half = len(items) // 2
            test.extend(items[i] for i in order[:half])
        test_ids = {row["id"] for row in test}
        folds.append(
            {
                "name": f"holdout_regulation:{repeat}",
                "test": test,
                "calibration": [row for row in rows if row["id"] not in test_ids],
            }
        )
    return folds


def collect_scores(rows: list[dict[str, Any]], score_fn: ScoreFn, progress: bool = True) -> list[dict[str, Any]]:
    scored = []
    started = time.perf_counter()
    for index, row in enumerate(rows, start=1):
        course, regulation = score_fn(row["query"])
        scored.append({**row, "retrieval_course": course, "retrieval_regulation": regulation})
        if progress:
            elapsed = time.perf_counter() - started
            eta = elapsed / index * (len(rows) - index)
            print(
                f"\r[{index}/{len(rows)}] {index / len(rows) * 100:5.1f}% "
                f"course={course:.3f} reg={regulation:.3f} ETA={eta:5.0f}s",
                end="",
                flush=True,
            )
    if progress:
        print()
    return scored


def run_folds(folds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results = []
    for fold in folds:
        selected, calibration_accuracy = select_thresholds(fold["calibration"])
        production_test = evaluate_thresholds(fold["test"], PRODUCTION)
        selected_test = evaluate_thresholds(fold["test"], selected)
        results.append(
            {
                "fold": fold["name"],
                "calibration_n": len(fold["calibration"]),
                "test_n": len(fold["test"]),
                "calibration_accuracy_pct": round(calibration_accuracy * 100.0, 2),
                **{f"selected_{key}": value for key, value in selected.items()},
                **{f"production_{key}": round(value, 2) for key, value in production_test.items()},
                **{f"selected_{key}": round(value, 2) for key, value in selected_test.items() if key != "n"},
            }
        )
    return results


def aggregate(results: list[dict[str, Any]]) -> dict[str, Any]:
    syllabus = [row for row in results if row["fold"].startswith("holdout_prodi:")]
    regulation = [row for row in results if row["fold"].startswith("holdout_regulation:")]

    def mean(rows: list[dict[str, Any]], prefix: str, field: str) -> float:
        values = [row[f"{prefix}_{field}"] for row in rows if f"{prefix}_{field}" in row]
        return float(np.mean(values)) if values else 0.0

    params = ["course_min", "reg_min", "margin"]
    return {
        "folds": len(results),
        "production_accuracy_pct": round(mean(results, "production", "accuracy_pct"), 2),
        "selected_accuracy_pct": round(mean(results, "selected", "accuracy_pct"), 2),
        "production_course_recall_pct": round(mean(syllabus, "production", "course_recall_pct"), 2),
        "selected_course_recall_pct": round(mean(syllabus, "selected", "course_recall_pct"), 2),
        "production_regulation_recall_pct": round(mean(regulation, "production", "regulation_recall_pct"), 2),
        "selected_regulation_recall_pct": round(mean(regulation, "selected", "regulation_recall_pct"), 2),
        "production_abstain_pct": round(mean(results, "production", "abstain_pct"), 2),
        "selected_abstain_pct": round(mean(results, "selected", "abstain_pct"), 2),
        "selected_params": {
            key: {
                "mean": round(float(np.mean([row[f"selected_{key}"] for row in results])), 4),
                "min": round(float(np.min([row[f"selected_{key}"] for row in results])), 4),
                "max": round(float(np.max([row[f"selected_{key}"] for row in results])), 4),
            }
            for key in params
        },
    }


def write_artifacts(scored: list[dict[str, Any]], results: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w") as handle:
        for row in scored:
            handle.write(json.dumps(row) + "\n")
    fields = list(results[0].keys())
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(summary, indent=2) + "\n")
    (OUT_DIR / "benchmark_summary.md").write_text(render_summary(summary))
    (OUT_DIR / "README.md").write_text(render_readme(summary))


def render_summary(summary: dict[str, Any]) -> str:
    params = "\n".join(
        f"| {key} | {value['mean']:.4f} | {value['min']:.4f} | {value['max']:.4f} |"
        for key, value in summary["selected_params"].items()
    )
    return (
        "# Ringkasan Benchmark: Stabilitas Ambang Holdout\n\n"
        f"Jumlah lipatan: {summary['folds']} (5 prodi + 20 split regulasi).\n\n"
        "| Metrik | Ambang produksi | Ambang dipilih ulang |\n"
        "|---|---:|---:|\n"
        f"| Akurasi test | {summary['production_accuracy_pct']:.2f}% | {summary['selected_accuracy_pct']:.2f}% |\n"
        f"| Course recall | {summary['production_course_recall_pct']:.2f}% | {summary['selected_course_recall_pct']:.2f}% |\n"
        f"| Regulation recall | {summary['production_regulation_recall_pct']:.2f}% | {summary['selected_regulation_recall_pct']:.2f}% |\n"
        f"| Abstain | {summary['production_abstain_pct']:.2f}% | {summary['selected_abstain_pct']:.2f}% |\n\n"
        "## Distribusi ambang terpilih antar lipatan\n\n"
        "| Parameter | Mean | Min | Max |\n|---|---:|---:|---:|\n"
        f"{params}\n\n"
        "## Kesimpulan\n\n"
        "Selisih akurasi test antara ambang produksi dan ambang yang dipilih ulang menunjukkan seberapa besar "
        "ambang saat ini bergantung pada data kalibrasi. Rentang min-max menunjukkan stabilitas pilihan antar stratum.\n"
    )


def render_readme(summary: dict[str, Any]) -> str:
    return (
        "# Exp-050 - Stabilitas Ambang Holdout\n\n"
        "## Hipotesis\n\n"
        "Ambang retrieval fallback (0.55 / 0.38 / 0.03) yang dikalibrasi pada 449 item tetap kompetitif "
        "ketika dipilih ulang tanpa stratum yang diuji.\n\n"
        "## Setup\n\n"
        "- 449 item GT_MASTER; skor course/regulation dari FAISS indices memakai satu embedding per kueri.\n"
        "- 5 lipatan leave-one-programme-out pada 369 item silabus.\n"
        "- 20 split stratifikasi 40/40 pada 80 item regulasi/SOP (seed 42).\n"
        "- Grid: course_min 0.45-0.65, reg_min 0.30-0.45, margin 0.00-0.05 (step 0.01).\n"
        "- Kalibrasi memilih akurasi tertinggi; tie-break ke titik terdekat dengan ambang produksi.\n\n"
        "## Artefak\n\n"
        "- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`\n\n"
        "## Batas\n\n"
        "Hanya ambang fallback yang dapat dipilih ulang. Anchor Tier 2 ditulis tangan dan Jev adalah layanan "
        "tertutup, sehingga kebocoran tuning keduanya tidak diukur oleh eksperimen ini.\n"
    )


def make_score_fn() -> ScoreFn:
    client = get_ollama_client()
    from src.knowledge.regulation_retriever import get_regulation_retriever
    from src.knowledge.retriever import get_course_retriever

    course_retriever = get_course_retriever()
    regulation_retriever = get_regulation_retriever()

    def score(query: str) -> tuple[float, float]:
        vector = np.asarray(client.embed(model=EMBED_MODEL, input=query)["embeddings"][0], dtype=np.float32)
        vector = vector / max(float(np.linalg.norm(vector)), 1e-12)
        _, scores = route_with_retrieval(
            query,
            vector,
            course_retriever=course_retriever,
            regulation_retriever=regulation_retriever,
        )
        return float(scores.get("retrieval_course", 0.0)), float(scores.get("retrieval_regulation", 0.0))

    return score


def main() -> None:
    items = json.loads(DEFAULT_GT_PATH.read_text())
    catalog = json.loads(CATALOG_PATH.read_text())
    prodi_by_code = {row["kode_mk"]: row["program_studi"] for row in catalog}
    rows = [
        {
            "id": str(item["id"]),
            "query": item["question"],
            "source_id": item["source_id"],
            "source_type": item["source_type"],
            "program_studi": prodi_by_code.get(item["source_id"], "UNKNOWN"),
            "expected": expected_label(item["source_type"]),
        }
        for item in items
    ]
    assert sum(1 for row in rows if row["expected"] == "COURSE_DISCOVERY" and row["program_studi"] == "UNKNOWN") == 0, "unmapped syllabus code"

    scored = collect_scores(rows, make_score_fn())
    syllabus = [row for row in scored if row["expected"] == "COURSE_DISCOVERY"]
    regulation = [row for row in scored if row["expected"] == "REGULATION_SOP"]
    folds = prodi_folds(syllabus) + regulation_folds(regulation)
    results = run_folds(folds)
    summary = aggregate(results)
    write_artifacts(scored, results, summary)
    print(json.dumps(summary, indent=2))
    print(f"wrote {OUT_DIR.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
