import numpy as np

from scripts.evaluate_holdout_threshold_stability import (
    PRODUCTION,
    decide,
    evaluate_thresholds,
    expected_label,
    select_thresholds,
)


def _row(course: float, regulation: float, expected: str) -> dict:
    return {
        "retrieval_course": course,
        "retrieval_regulation": regulation,
        "expected": expected,
    }


def test_expected_label_splits_syllabus_from_regulation_and_sop():
    assert expected_label("Silabus Wajib") == "COURSE_DISCOVERY"
    assert expected_label("Regulasi Akademik") == "REGULATION_SOP"
    assert expected_label("SOP Layanan") == "REGULATION_SOP"


def test_decide_matches_production_semantics():
    assert decide(0.70, 0.42, PRODUCTION) == "COURSE_DISCOVERY"
    assert decide(0.32, 0.52, PRODUCTION) == "REGULATION_SOP"
    assert decide(0.50, 0.49, PRODUCTION) == "FALLBACK_ALL"
    assert decide(0.30, 0.30, PRODUCTION) == "FALLBACK_ALL"


def test_select_thresholds_recovers_a_separating_grid_point():
    rows = [
        _row(0.62, 0.30, "COURSE_DISCOVERY"),
        _row(0.58, 0.31, "COURSE_DISCOVERY"),
        _row(0.20, 0.44, "REGULATION_SOP"),
        _row(0.21, 0.41, "REGULATION_SOP"),
    ]
    params, accuracy = select_thresholds(rows)

    assert accuracy == 1.0
    assert params["course_min"] <= 0.58
    assert params["reg_min"] <= 0.41


def test_evaluate_thresholds_reports_per_class_recall_and_abstain():
    rows = [
        _row(0.62, 0.30, "COURSE_DISCOVERY"),
        _row(0.20, 0.44, "REGULATION_SOP"),
        _row(0.40, 0.40, "COURSE_DISCOVERY"),
    ]
    metrics = evaluate_thresholds(rows, PRODUCTION)

    assert metrics["n"] == 3.0
    assert metrics["course_recall_pct"] == 50.0
    assert metrics["regulation_recall_pct"] == 100.0
    assert np.isclose(metrics["abstain_pct"], 100.0 / 3.0)
