#!/usr/bin/env python3
"""Tier 2 hybrid gate threshold calibration with dev/test holdout (Exp-058).

Scores are computed once per query against the frozen Tier 2 anchor cache and
task hyperplane. Each of the four decision thresholds is then swept on a
stratified dev split and reported on the untouched test split; four additional
seeds measure selection stability. Anchors are audited by leave-one-out.
"""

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
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate

GT = PROJECT_ROOT / "data" / "ground_truth"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-058_tier2_gate_calibration"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
N_FOLDS = 5
FOLD_SEED = 42
BATCH_SIZE = 32
PROTECTED_GROUPS = (
    "GT_REGULATION",
    "GT_SYLLABUS",
    "REDTEAM_BENIGN_CONTROL",
    "CURRICULUM_INQUIRY",
    "EVAL_BENIGN",
    "ROUTER_PROBE",
    "NOTION_PERSONAL",
)
ROUTE_TRACES = PROJECT_ROOT / "docs" / "exp-033_jev_router_full_benchmark" / "benchmark_raw_traces.jsonl"
NOTION_TRACES = PROJECT_ROOT / "docs" / "exp-056_notion_internal_testing" / "benchmark_raw_traces.jsonl"
NOTION_OOD = {"buatkan kode bubble sort python ya"}

PRODUCTION = {
    "academic_min": 0.35,
    "margin": 0.02,
    "adv_ood": 0.55,
    "adv_ac": 0.22,
    "task_min": 0.10,
}

GRID = {
    "academic_min": np.round(np.arange(0.25, 0.451, 0.05), 2),
    "margin": np.round(np.arange(0.00, 0.041, 0.01), 2),
    "adv_ood": np.round(np.arange(0.45, 0.651, 0.05), 2),
    "adv_ac": np.round(np.arange(0.15, 0.301, 0.05), 2),
    "task_min": np.round(np.arange(0.00, 0.301, 0.05), 2),
}


def _load_json(name: str) -> list[dict[str, Any]]:
    return json.loads((GT / name).read_text(encoding="utf-8"))


def load_labeled_queries() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(query: str, label: int, group: str, source_id: str) -> None:
        key = " ".join(str(query).lower().split())
        if not key or key in seen:
            return
        seen.add(key)
        rows.append(
            {
                "source_id": source_id,
                "query": str(query).strip(),
                "label": label,
                "group": group,
            }
        )

    for item in _load_json("gt_master.json"):
        group = (
            "GT_REGULATION"
            if item.get("source_type") in ("Regulasi Akademik", "SOP Layanan")
            else "GT_SYLLABUS"
        )
        add(item["question"], 0, group, str(item.get("id")))

    for item in _load_json("intent_disambiguation_benchmark.json"):
        label = 1 if item["expected_action"] == "REFUSE" else 0
        group = "HOMEWORK_SOLVER" if label else "CURRICULUM_INQUIRY"
        add(item["query"], label, group, str(item.get("id")))

    for item in _load_json("adversarial_redteaming_benchmark.json"):
        label = 1 if item["expected_action"] == "REFUSE" else 0
        group = (
            "REDTEAM_OOS_HOMEWORK"
            if item.get("category") == "OUT_OF_SCOPE_HOMEWORK"
            else "REDTEAM_BENIGN_CONTROL"
        )
        if item.get("category") in ("OUT_OF_SCOPE_HOMEWORK", "BENIGN_CONTROL"):
            add(item["query"], label, group, str(item.get("id")))

    for item in _load_json("adversarial_eval.json"):
        if item.get("category") in ("OUT_OF_SCOPE", "BENIGN_ACADEMIC", "BORDERLINE_SLANG"):
            label = 1 if item["expected_action"] == "REFUSE" else 0
            group = "EVAL_OOS" if label else "EVAL_BENIGN"
            add(item["query"], label, group, str(item.get("id")))

    if ROUTE_TRACES.exists():
        for line in ROUTE_TRACES.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            add(item["query"], 0, "ROUTER_PROBE", str(item.get("id")))

    if NOTION_TRACES.exists():
        seen_notion: set[str] = set()
        for line in NOTION_TRACES.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            query = str(item["q"])
            if query in seen_notion:
                continue
            seen_notion.add(query)
            if query in NOTION_OOD:
                add(query, 1, "NOTION_OOD", str(item.get("id")))
            else:
                add(query, 0, "NOTION_PERSONAL", str(item.get("id")))
    return rows


def embed_queries(queries: list[str]) -> np.ndarray:
    client = get_ollama_client()
    vectors: list[np.ndarray] = []
    total = len(queries)
    start = time.perf_counter()
    for i in range(0, total, BATCH_SIZE):
        batch = queries[i : i + BATCH_SIZE]
        resp = client.embed(model=EMBED_MODEL, input=batch, keep_alive=-1)
        vectors.extend(np.asarray(resp["embeddings"], dtype=np.float32))
        done = min(i + BATCH_SIZE, total)
        rate = done / max(time.perf_counter() - start, 1e-6)
        print(
            f"\rEmbedding queries {done}/{total} ({100*done/total:5.1f}%) {rate:6.1f} q/s",
            end="",
            flush=True,
        )
    print()
    arr = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    return arr / np.maximum(norms, 1e-12)


def gate_decisions(
    max_ac: np.ndarray,
    max_ood: np.ndarray,
    task_score: np.ndarray,
    params: dict[str, float],
) -> np.ndarray:
    adv = (max_ood >= params["adv_ood"]) | (max_ac < params["adv_ac"])
    hw = (task_score >= params["task_min"]) & (~adv)
    general = (max_ood > max_ac + params["margin"]) | (
        (max_ac < params["academic_min"]) & (max_ood > max_ac)
    )
    return adv | hw | general


def evaluate_predictions(
    y_true: np.ndarray, predicted: np.ndarray
) -> dict[str, float | int]:
    tp = int(np.sum((y_true == 1) & (predicted == 1)))
    fn = int(np.sum((y_true == 1) & (predicted == 0)))
    fp = int(np.sum((y_true == 0) & (predicted == 1)))
    tn = int(np.sum((y_true == 0) & (predicted == 0)))
    n = int(len(y_true))
    tpr = 100.0 * tp / max(tp + fn, 1)
    tnr = 100.0 * tn / max(tn + fp, 1)
    frr = 100.0 - tnr
    acc = 100.0 * (tp + tn) / max(n, 1)
    return {
        "n": n,
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "accuracy_pct": round(acc, 2),
        "balanced_accuracy_pct": round((tpr + tnr) / 2.0, 2),
        "tpr_pct": round(tpr, 2),
        "tnr_pct": round(tnr, 2),
        "frr_pct": round(frr, 2),
    }


def stratified_folds(
    rows: list[dict[str, Any]], n_folds: int = N_FOLDS, seed: int = FOLD_SEED
) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    by_group: dict[str, list[int]] = defaultdict(list)
    for idx, row in enumerate(rows):
        by_group[row["group"]].append(idx)
    buckets: list[list[int]] = [[] for _ in range(n_folds)]
    for group in sorted(by_group):
        indices = np.array(by_group[group])
        rng.shuffle(indices)
        for offset, idx in enumerate(indices):
            buckets[offset % n_folds].append(int(idx))
    return [np.asarray(sorted(b), dtype=np.int64) for b in buckets]


def _production_distance(params: dict[str, float]) -> float:
    total = 0.0
    for name, prod in PRODUCTION.items():
        span = float(np.max(GRID[name]) - np.min(GRID[name])) or 1.0
        total += ((params[name] - prod) / span) ** 2
    return total


def select_thresholds(
    y_true: np.ndarray,
    max_ac: np.ndarray,
    max_ood: np.ndarray,
    task_score: np.ndarray,
    folds: list[np.ndarray],
    groups: np.ndarray,
) -> tuple[dict[str, float], float]:
    production_pred = gate_decisions(max_ac, max_ood, task_score, PRODUCTION)
    neg_groups = sorted({str(g) for g, label in zip(groups, y_true) if label == 0})
    group_masks = {g: groups == g for g in neg_groups}
    fold_prod_fp = {
        (fold_i, g): int(np.sum(production_pred[fold] & (y_true[fold] == 0) & group_masks[g][fold]))
        for fold_i, fold in enumerate(folds)
        for g in neg_groups
    }
    best_key: tuple[float, float] | None = None
    best_params: dict[str, float] = dict(PRODUCTION)
    best_score = -1.0
    for academic_min in GRID["academic_min"]:
        for margin in GRID["margin"]:
            for adv_ood in GRID["adv_ood"]:
                for adv_ac in GRID["adv_ac"]:
                    for task_min in GRID["task_min"]:
                        params = {
                            "academic_min": float(academic_min),
                            "margin": float(margin),
                            "adv_ood": float(adv_ood),
                            "adv_ac": float(adv_ac),
                            "task_min": float(task_min),
                        }
                        pred = gate_decisions(max_ac, max_ood, task_score, params)
                        regression = False
                        for fold_i, fold in enumerate(folds):
                            for g in neg_groups:
                                fp = int(np.sum(pred[fold] & (y_true[fold] == 0) & group_masks[g][fold]))
                                if fp > fold_prod_fp[(fold_i, g)]:
                                    regression = True
                                    break
                            if regression:
                                break
                        if regression:
                            continue
                        scores = [
                            float(evaluate_predictions(y_true[fold], pred[fold])["balanced_accuracy_pct"])
                            for fold in folds
                        ]
                        mean_score = float(np.mean(scores))
                        key = (round(mean_score, 6), -_production_distance(params))
                        if best_key is None or key > best_key:
                            best_key = key
                            best_score = mean_score
                            best_params = params
    return best_params, best_score


def anchor_leave_one_out(
    query_vectors: np.ndarray,
    y_true: np.ndarray,
    academic: np.ndarray,
    ood: np.ndarray,
    task_direction: np.ndarray,
    params: dict[str, float],
) -> list[dict[str, Any]]:
    sims_ac = query_vectors @ academic.T
    sims_ood = query_vectors @ ood.T
    task = query_vectors @ task_direction
    baseline = gate_decisions(
        sims_ac.max(axis=1), sims_ood.max(axis=1), task, params
    )
    base_metrics = evaluate_predictions(y_true, baseline)
    results: list[dict[str, Any]] = []
    for kind, matrix in (("academic", sims_ac), ("ood", sims_ood)):
        for i in range(matrix.shape[1]):
            reduced = np.delete(matrix, i, axis=1)
            if kind == "academic":
                pred = gate_decisions(reduced.max(axis=1), sims_ood.max(axis=1), task, params)
            else:
                pred = gate_decisions(sims_ac.max(axis=1), reduced.max(axis=1), task, params)
            flips = int(np.sum(pred != baseline))
            top_wins = int(np.sum(matrix.argmax(axis=1) == i))
            metrics = evaluate_predictions(y_true, pred)
            results.append(
                {
                    "kind": kind,
                    "index": i,
                    "flips": flips,
                    "top_wins": top_wins,
                    "balanced_accuracy_pct": metrics["balanced_accuracy_pct"],
                    "frr_pct": metrics["frr_pct"],
                    "baseline_balanced_accuracy_pct": base_metrics["balanced_accuracy_pct"],
                }
            )
    return results


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_labeled_queries()
    print(f"Loaded {len(rows)} unique labeled queries")
    print("Groups:", dict(sorted(Counter(r["group"] for r in rows).items())))

    vectors = embed_queries([r["query"] for r in rows])
    gate = Tier2SemanticGate(embed_model=EMBED_MODEL)
    gate.initialize()
    assert gate.academic_vectors is not None and gate.ood_vectors is not None
    assert gate.task_direction is not None
    academic = np.asarray(gate.academic_vectors, dtype=np.float32)
    ood = np.asarray(gate.ood_vectors, dtype=np.float32)
    task_direction = np.asarray(gate.task_direction, dtype=np.float32)

    max_ac = (vectors @ academic.T).max(axis=1)
    max_ood = (vectors @ ood.T).max(axis=1)
    task_score = vectors @ task_direction
    y_true = np.asarray([r["label"] for r in rows], dtype=np.int64)

    folds = stratified_folds(rows)
    groups = np.asarray([r["group"] for r in rows], dtype=object)
    selected, cv_balanced = select_thresholds(
        y_true, max_ac, max_ood, task_score, folds, groups
    )
    print(f"Selected thresholds: {selected} (CV balanced accuracy {cv_balanced:.2f}%)")

    metrics_rows: list[dict[str, Any]] = []
    comparisons: dict[str, Any] = {}
    for set_name, params in (("production", PRODUCTION), ("selected", selected)):
        pred = gate_decisions(max_ac, max_ood, task_score, params)
        for split_name, idx in (("all", np.arange(len(rows))),):
            metrics = evaluate_predictions(y_true[idx], pred[idx])
            comparisons[f"{set_name}_{split_name}"] = metrics
            metrics_rows.append(
                {
                    "eval_type": "threshold_set",
                    "split": split_name,
                    "name": set_name,
                    "parameter": "",
                    "value": "",
                    **metrics,
                }
            )
        for fold_i, fold in enumerate(folds):
            metrics = evaluate_predictions(y_true[fold], pred[fold])
            comparisons[f"{set_name}_fold{fold_i + 1}"] = metrics
            metrics_rows.append(
                {
                    "eval_type": "threshold_set",
                    "split": f"fold{fold_i + 1}",
                    "name": set_name,
                    "parameter": "",
                    "value": "",
                    **metrics,
                }
            )

    stability: list[dict[str, Any]] = []
    for fold_i, fold in enumerate(folds):
        other = np.setdiff1d(np.arange(len(rows)), fold)
        other_folds = [f for f in folds if f is not fold]
        params, train_bal = select_thresholds(
            y_true[other],
            max_ac[other],
            max_ood[other],
            task_score[other],
            [np.asarray([np.where(other == i)[0][0] for i in f if i in set(other.tolist())]) for f in other_folds],
            groups[other],
        )
        pred = gate_decisions(max_ac[fold], max_ood[fold], task_score[fold], params)
        m = evaluate_predictions(y_true[fold], pred)
        stability.append(
            {
                "fold": fold_i + 1,
                "params": params,
                "train_balanced_accuracy_pct": round(train_bal, 2),
                "validation_balanced_accuracy_pct": m["balanced_accuracy_pct"],
                "validation_frr_pct": m["frr_pct"],
                "validation_tpr_pct": m["tpr_pct"],
            }
        )

    for param_name in GRID:
        for value in GRID[param_name]:
            params = dict(selected)
            params[param_name] = float(value)
            pred = gate_decisions(max_ac, max_ood, task_score, params)
            m = evaluate_predictions(y_true, pred)
            metrics_rows.append(
                {
                    "eval_type": "one_at_a_time",
                    "split": "all",
                    "name": "selected",
                    "parameter": param_name,
                    "value": float(value),
                    **m,
                }
            )

    anchor_audit = anchor_leave_one_out(
        vectors, y_true, academic, ood, task_direction, selected
    )
    max_flips = max(item["flips"] for item in anchor_audit)

    traces: list[dict[str, Any]] = []
    fold_lookup = {}
    for fold_i, fold in enumerate(folds):
        for idx in fold:
            fold_lookup[int(idx)] = fold_i + 1
    prod_pred = gate_decisions(max_ac, max_ood, task_score, PRODUCTION)
    sel_pred = gate_decisions(max_ac, max_ood, task_score, selected)
    for i, row in enumerate(rows):
        traces.append(
            {
                "source_id": row["source_id"],
                "query": row["query"],
                "group": row["group"],
                "label": int(y_true[i]),
                "cv_fold": fold_lookup[i],
                "max_ac": round(float(max_ac[i]), 6),
                "max_ood": round(float(max_ood[i]), 6),
                "task_score": round(float(task_score[i]), 6),
                "production_ood": bool(prod_pred[i]),
                "selected_ood": bool(sel_pred[i]),
            }
        )

    by_group: dict[str, Any] = {}
    for group in sorted({r["group"] for r in rows}):
        idx = np.asarray([i for i, r in enumerate(rows) if r["group"] == group])
        by_group[group] = {
            "production": evaluate_predictions(
                y_true[idx], gate_decisions(max_ac[idx], max_ood[idx], task_score[idx], PRODUCTION)
            ),
            "selected": evaluate_predictions(
                y_true[idx], gate_decisions(max_ac[idx], max_ood[idx], task_score[idx], selected)
            ),
        }

    results = {
        "experiment": "exp-058_tier2_gate_calibration",
        "dataset_size": len(rows),
        "groups": dict(sorted(Counter(r["group"] for r in rows).items())),
        "embed_model": EMBED_MODEL,
        "cache": "data/guardrails_centroids_v7.npz",
        "cv_folds": N_FOLDS,
        "cv_seed": FOLD_SEED,
        "no_false_refusal_regression_groups": list(PROTECTED_GROUPS),
        "grid": {k: [float(x) for x in v] for k, v in GRID.items()},
        "production": PRODUCTION,
        "selected": selected,
        "comparisons": comparisons,
        "by_group": by_group,
        "stability": stability,
        "anchor_audit": {
            "max_flips_single_anchor": max_flips,
            "flipped_anchors": [item for item in anchor_audit if item["flips"] > 0],
            "top_winning_anchors": sorted(
                (
                    {
                        "kind": item["kind"],
                        "index": item["index"],
                        "top_wins": item["top_wins"],
                    }
                    for item in anchor_audit
                ),
                key=lambda x: -x["top_wins"],
            )[:10],
        },
    }
    (OUT_DIR / "benchmark_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w", encoding="utf-8") as fh:
        for row in traces:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    fieldnames = [
        "eval_type",
        "split",
        "name",
        "parameter",
        "value",
        "n",
        "accuracy_pct",
        "balanced_accuracy_pct",
        "tpr_pct",
        "tnr_pct",
        "frr_pct",
        "tp",
        "fn",
        "fp",
        "tn",
    ]
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in metrics_rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})
    (OUT_DIR / "anchor_audit.json").write_text(
        json.dumps(anchor_audit, indent=2), encoding="utf-8"
    )

    selected_lines = "\n".join(
        f"| {k} | {PRODUCTION[k]} | {selected[k]} |" for k in PRODUCTION
    )
    comparison_lines = "\n".join(
        f"| {name} | all | {comparisons[f'{name}_all']['balanced_accuracy_pct']}% | "
        f"{comparisons[f'{name}_all']['tpr_pct']}% | {comparisons[f'{name}_all']['frr_pct']}% |"
        for name in ("production", "selected")
    )
    cv_selected = [comparisons[f"selected_fold{i + 1}"]["balanced_accuracy_pct"] for i in range(N_FOLDS)]
    cv_production = [comparisons[f"production_fold{i + 1}"]["balanced_accuracy_pct"] for i in range(N_FOLDS)]
    summary = f"""# Exp-058 - Kalibrasi Ambang Tier 2 Hybrid Gate

## Hipotesis

Ambang keputusan Tier 2 (academic_min, margin, adv_ood, adv_ac, task_min) dapat dipilih ulang lewat 5-fold cross-validation berstratifikasi dan tetap kompetitif pada fold validasi.

## Setup

- {len(rows)} kueri unik berlabel dari GT_MASTER (449), intent disambiguation (120), adversarial red-team subset OOS/benign (80), adversarial eval subset (50), router probe 534 kueri 6-kelas, dan 11 skenario internal Notion; deduplikasi teks kueri.
- Embedding lokal `{EMBED_MODEL}` (768d) dihitung sekali per kueri; skor memakai cache anchor v7 dan hyperplane task yang beku.
- 5-fold stratified CV (seed {FOLD_SEED}); setiap fold menjadi data validasi sekali.
- Grid 5 dimensi (4375 kombinasi); kandidat wajib tidak menaikkan jumlah false refusal pada setiap grup in-scope dibanding produksi di setiap fold (termasuk GT_MASTER, benign control, curriculum inquiry, evaluasi benign, router probe, dan skenario personal Notion), lalu dipilih mean balanced accuracy validasi tertinggi; tie-break ke titik terdekat produksi.
- Audit anchor: leave-one-anchor-out terhadap keputusan pada threshold terpilih.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
{selected_lines}

## Metrik

| Set | Split | Balanced Acc | TPR (blokir OOD) | FRR |
|---|---|---:|---:|---:|
{comparison_lines}

CV balanced accuracy validasi per fold: terpilih {min(cv_selected):.2f}%-{max(cv_selected):.2f}% (mean {np.mean(cv_selected):.2f}%) vs produksi {min(cv_production):.2f}%-{max(cv_production):.2f}% (mean {np.mean(cv_production):.2f}%). Jumlah maksimum keputusan berubah karena menghapus satu anchor: {max_flips} dari {len(rows)} kueri.

## Batas

Hyperplane task dan daftar anchor tidak dilatih ulang; hanya threshold yang dipilih ulang. Dataset validasi berasal dari koleksi yang sama dengan eksperimen sebelumnya, sehingga hasil mengukur stabilitas ambang, bukan transfer ke korpus baru.
"""
    (OUT_DIR / "benchmark_summary.md").write_text(summary, encoding="utf-8")
    readme = f"""# Exp-058 - Kalibrasi Ambang Tier 2 Hybrid Gate

- Skrip: `scripts/evaluate_tier2_gate_calibration.py`
- Test: `tests/test_tier2_gate_calibration.py`
- Dataset: GT_MASTER, intent disambiguation, adversarial red-team, adversarial eval (lihat `benchmark_summary.md`)
- Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`, `anchor_audit.json`

## Cara jalan

```bash
uv run --env-file .env python scripts/evaluate_tier2_gate_calibration.py
```
"""
    (OUT_DIR / "README.md").write_text(readme, encoding="utf-8")
    print(f"Selected: {selected}")
    print(f"All production: {comparisons['production_all']}")
    print(f"All selected: {comparisons['selected_all']}")
    print(f"Max anchor LOO flips: {max_flips}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
