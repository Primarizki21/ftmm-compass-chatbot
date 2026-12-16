import json
from pathlib import Path

import numpy as np

from scripts.evaluate_tier2_gate_calibration import (
    PRODUCTION,
    evaluate_predictions,
    gate_decisions,
)
from src.guardrails.tier2_semantic_gate import (
    ADVERSARIAL_ACADEMIC_FLOOR,
    ADVERSARIAL_OOD_THRESHOLD,
    DEFAULT_TASK_THRESHOLD,
    Tier2SemanticGate,
)

ARTIFACT = Path("docs/exp-058_tier2_gate_calibration/benchmark_results.json")


def test_gate_decisions_matches_three_branch_rule():
    params = dict(PRODUCTION)
    ac = np.array([0.50, 0.50, 0.28, 0.60, 0.60])
    ood = np.array([0.30, 0.56, 0.30, 0.64, 0.30])
    task = np.array([0.00, 0.00, 0.00, 0.00, 0.20])
    predicted = gate_decisions(ac, ood, task, params)
    assert predicted.tolist() == [False, True, True, True, True]


def test_evaluate_predictions_reports_rates_and_counts():
    y_true = np.array([1, 1, 0, 0, 0])
    predicted = np.array([1, 0, 1, 0, 0])
    metrics = evaluate_predictions(y_true, predicted)
    assert metrics["tp"] == 1
    assert metrics["fn"] == 1
    assert metrics["fp"] == 1
    assert metrics["tn"] == 2
    assert metrics["tpr_pct"] == 50.0
    assert metrics["frr_pct"] == 33.33
    assert metrics["balanced_accuracy_pct"] == 58.33


def test_production_gate_matches_calibrated_defaults():
    gate = Tier2SemanticGate(embed_model="test")
    assert gate.academic_threshold == 0.25
    assert gate.margin == 0.01
    assert gate.task_threshold == DEFAULT_TASK_THRESHOLD == 0.10
    assert ADVERSARIAL_OOD_THRESHOLD == 0.55
    assert ADVERSARIAL_ACADEMIC_FLOOR == 0.15


def test_calibration_artifact_records_selected_and_holdout_metrics():
    if not ARTIFACT.exists():
        return
    results = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    selected = results["selected"]
    assert selected["academic_min"] == 0.25
    assert selected["margin"] == 0.01
    assert selected["task_min"] == 0.10
    assert results["comparisons"]["selected_all"]["tpr_pct"] >= results["comparisons"]["production_all"]["tpr_pct"]
    assert results["comparisons"]["selected_all"]["frr_pct"] <= results["comparisons"]["production_all"]["frr_pct"]
    assert results["anchor_audit"]["max_flips_single_anchor"] <= len(results["groups"]) * 2
