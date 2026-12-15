from scripts.evaluate_llm_router_baseline import (
    expected_route,
    macro_f1,
    parse_router_response,
    summarise,
)


def _record(expected: str, predicted: str | None, latency: float = 100.0) -> dict:
    return {
        "expected": expected,
        "predicted": predicted,
        "latency_ms": latency,
        "prompt_tokens": 10,
        "completion_tokens": 5,
    }


def test_parse_router_response_accepts_json_and_fences():
    assert parse_router_response('{"label": "chat_only", "confidence": 0.9}') == ("CHAT_ONLY", 0.9)
    assert parse_router_response('```json\n{"label": "REGULATION_SOP", "confidence": 2}\n```') == (
        "REGULATION_SOP",
        1.0,
    )


def test_parse_router_response_rejects_unknown_label_and_garbage():
    assert parse_router_response('{"label": "NONSENSE", "confidence": 0.9}') == (None, 0.0)
    assert parse_router_response("no json here") == (None, 0.0)


def test_expected_route_splits_syllabus_from_regulation_and_sop():
    assert expected_route("Silabus Wajib") == "COURSE_DISCOVERY"
    assert expected_route("Silabus Pilihan") == "COURSE_DISCOVERY"
    assert expected_route("Regulasi Akademik") == "REGULATION_SOP"
    assert expected_route("SOP Layanan") == "REGULATION_SOP"


def test_macro_f1_ignores_invalid_predictions():
    expected = ["A", "A", "B", "B"]
    predicted = ["A", "B", "B", None]

    assert round(macro_f1(expected, predicted, ["A", "B"]), 6) == round(7 / 12, 6)


def test_summarise_counts_invalid_responses_and_support():
    records = [_record("A", "A"), _record("A", "B"), _record("B", None)]
    summary = summarise(records, ["A", "B"])

    assert summary["n"] == 3
    assert summary["accuracy_pct"] == 33.33
    assert summary["invalid_responses"] == 1
    assert summary["label_support"] == {"A": 2, "B": 1}
    assert summary["by_stratum"]["A"]["accuracy_pct"] == 50.0
