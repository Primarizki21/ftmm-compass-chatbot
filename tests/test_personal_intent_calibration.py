import json
from pathlib import Path

import numpy as np

from scripts.evaluate_personal_intent_calibration import _metrics, _predict_idx
from src.engine.tools.personal_tools import PersonalIntentRouter

ARTIFACT = Path("docs/exp-063_personal_intent_calibration/benchmark_results.json")


def test_predict_idx_applies_three_gates():
    top_idx = np.array([0, 1, 2, 3])
    top_score = np.array([0.70, 0.65, 0.67, 0.80])
    second = np.array([0.60, 0.60, 0.66, 0.70])
    non_score = np.array([0.40, 0.40, 0.40, 0.75])
    params = {"threshold": 0.67, "contrast_margin": 0.06, "margin_threshold": 0.02}
    pred = _predict_idx(top_idx, top_score, second, non_score, params)
    assert pred.tolist() == [0, -1, -1, -1]


def test_metrics_counts_non_personal_abstention_as_correct():
    y_idx = np.array([0, 1, 4, 4])
    pred_idx = np.array([0, -1, -1, 2])
    result = _metrics(y_idx, pred_idx)
    assert result["false_personal_count"] == 1
    assert result["per_class_recall_pct"]["NON_PERSONAL"] == 50.0


def test_personal_router_defaults_match_calibration_artifact():
    router = PersonalIntentRouter(embed_model="test")
    assert router.threshold == 0.67
    assert router.contrast_margin == 0.06
    assert router.margin_threshold == 0.02
    if not ARTIFACT.exists():
        return
    results = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    assert results["selected"] == {
        "threshold": 0.67,
        "contrast_margin": 0.06,
        "margin_threshold": 0.02,
    }
    assert results["selected_all"]["accuracy_pct"] > results["production_all"]["accuracy_pct"]
    assert results["selected_all"]["false_personal_count"] == 0
