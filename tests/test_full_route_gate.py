from scripts.evaluate_full_route_gate import (
    COURSE_DISCOVERY,
    REGULATION_SOP,
    expected_route,
    is_tolerant_match,
    summarize,
)


def _trace(index: int, expected: str, route: str, blocked: bool = False) -> dict:
    return {
        "id": str(index),
        "source_type": "Silabus Wajib" if expected == COURSE_DISCOVERY else "Regulasi Akademik",
        "expected_route": expected,
        "route": route,
        "route_strict_match": route == expected,
        "route_tolerant_match": is_tolerant_match(expected, route),
        "tier2_blocked": blocked,
        "route_backend": "jev",
        "retry_attempts": 1,
        "route_latency_ms": 500.0,
        "gate_latency_ms": 0.05,
        "embedding_latency_ms": 200.0,
        "cost_usd": 0.0001,
    }


def _dataset() -> list[dict]:
    traces = [_trace(i, COURSE_DISCOVERY, COURSE_DISCOVERY) for i in range(369)]
    traces += [_trace(369 + i, REGULATION_SOP, REGULATION_SOP) for i in range(80)]
    return traces


def test_expected_route_mapping():
    assert expected_route("Regulasi Akademik") == REGULATION_SOP
    assert expected_route("SOP Layanan") == REGULATION_SOP
    assert expected_route("Silabus Wajib") == COURSE_DISCOVERY
    assert expected_route("Silabus Pilihan") == COURSE_DISCOVERY


def test_tolerant_course_routes():
    assert is_tolerant_match(COURSE_DISCOVERY, COURSE_DISCOVERY)
    assert is_tolerant_match(COURSE_DISCOVERY, "PREREQUISITE")
    assert is_tolerant_match(COURSE_DISCOVERY, "DEGREE_PLANNING")
    assert not is_tolerant_match(COURSE_DISCOVERY, "SKS_CALCULATION")
    assert not is_tolerant_match(REGULATION_SOP, "PREREQUISITE")


def test_acceptance_boundaries():
    traces = _dataset()
    for row in traces[:2]:
        row["route"] = "PREREQUISITE"
        row["route_strict_match"] = False
        row["route_tolerant_match"] = True
    for row in traces[-6:]:
        row["tier2_blocked"] = True

    summary = summarize(traces, {})["summary"]
    assert summary["strict_correct"] == 447
    assert summary["tolerant_correct"] == 449
    assert summary["frr_pct"] == 1.34
    assert summary["acceptance"]["all_pass"] is True

    traces[2]["route"] = "SKS_CALCULATION"
    traces[2]["route_strict_match"] = False
    traces[2]["route_tolerant_match"] = False
    assert summarize(traces, {})["summary"]["acceptance"]["all_pass"] is False
    traces[2]["route"] = COURSE_DISCOVERY
    traces[2]["route_strict_match"] = True
    traces[2]["route_tolerant_match"] = True

    traces[-1]["tier2_blocked"] = False
    traces.append(_trace(999, REGULATION_SOP, "SKS_CALCULATION"))
    result = summarize(traces, {})["summary"]
    assert result["regulation_to_sks"] == 1
    assert result["acceptance"]["zero_regulation_to_sks"] is False
    assert result["acceptance"]["frr_at_most_1_34_pct"] is True
