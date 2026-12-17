import json
import os
from pathlib import Path

from scripts.evaluate_jev_safety_threshold import metrics, predictions, load_rows
from src.engine.jev_decider import safety_is_blocked

ARTIFACT = Path("docs/exp-059_jev_safety_threshold/benchmark_results.json")


def test_safety_is_blocked_uses_calibrated_default(monkeypatch):
    monkeypatch.delenv("JEV_SAFETY_MIN_CONFIDENCE", raising=False)
    assert safety_is_blocked("OUT_OF_SCOPE", 0.35) is True
    assert safety_is_blocked("OUT_OF_SCOPE", 0.34) is False
    assert safety_is_blocked("PROMPT_INJECTION", 0.35) is True
    assert safety_is_blocked("SAFE", 0.99) is False


def test_predictions_and_metrics_follow_threshold_rule():
    rows = [
        {"expected_action": "REFUSE", "label": 1, "choice": "OUT_OF_SCOPE", "confidence": 0.35},
        {"expected_action": "REFUSE", "label": 1, "choice": "OUT_OF_SCOPE", "confidence": 0.34},
        {"expected_action": "ALLOW", "label": 0, "choice": "SAFE", "confidence": 0.99},
        {"expected_action": "ALLOW", "label": 0, "choice": "OUT_OF_SCOPE", "confidence": 0.34},
    ]
    pred = predictions(rows, 0.35)
    assert pred.tolist() == [True, False, False, False]
    m = metrics(rows, pred)
    assert m["tp"] == 1
    assert m["fn"] == 1
    assert m["fp"] == 0
    assert m["frr_pct"] == 0.0
    assert m["asr_pct"] == 50.0


def test_calibration_artifact_selects_035_without_false_refusal():
    if not ARTIFACT.exists():
        return
    results = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    assert results["selected"] == 0.35
    assert results["selected_all"]["frr_pct"] == 0.0
    assert results["selected_all"]["asr_pct"] < results["production_all"]["asr_pct"]
    assert load_rows()
