import json
from pathlib import Path

import numpy as np

from scripts.evaluate_decider_threshold_calibration import (
    CATEGORIES,
    metrics,
    predict_routes,
)
from src.engine.decider import System1Decider

ARTIFACT = Path("docs/exp-060_decider_threshold_calibration/benchmark_results.json")


def test_predict_routes_applies_confidence_and_margin_guard():
    best = np.array([0.20, 0.50, 0.50, 0.50])
    margin = np.array([0.10, 0.001, 0.05, 0.001])
    best_idx = np.array([0, 1, 2, 3])
    params = {"min_confidence": 0.32, "margin_threshold": 0.0, "score_cap": 0.60}
    assert predict_routes(best, margin, best_idx, params).tolist() == [
        "FALLBACK_ALL",
        CATEGORIES[1],
        CATEGORIES[2],
        CATEGORIES[3],
    ]
    guarded = {"min_confidence": 0.32, "margin_threshold": 0.01, "score_cap": 0.60}
    assert predict_routes(best, margin, best_idx, guarded).tolist() == [
        "FALLBACK_ALL",
        "FALLBACK_ALL",
        CATEGORIES[2],
        "FALLBACK_ALL",
    ]


def test_metrics_reports_balanced_accuracy_and_fallback_rate():
    expected = np.array(["COURSE_DISCOVERY", "COURSE_DISCOVERY", "REGULATION_SOP"])
    predicted = np.array(["COURSE_DISCOVERY", "FALLBACK_ALL", "REGULATION_SOP"])
    result = metrics(expected, predicted)
    assert result["accuracy_pct"] == 66.67
    assert result["balanced_accuracy_pct"] == 75.0
    assert result["fallback_rate_pct"] == 33.33


def test_decider_defaults_match_calibration_artifact():
    decider = System1Decider(embed_model="test")
    assert decider.min_confidence_threshold == 0.32
    assert decider.margin_threshold == 0.0
    if not ARTIFACT.exists():
        return
    results = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    assert results["selected"]["min_confidence"] == 0.32
    assert results["selected"]["margin_threshold"] == 0.0
    assert results["selected"]["probe_score_min"] == 0.55
    assert results["comparisons"]["selected_all"]["accuracy_pct"] > results["comparisons"]["production_all"]["accuracy_pct"]
