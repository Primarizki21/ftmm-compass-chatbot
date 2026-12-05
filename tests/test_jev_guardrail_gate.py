from scripts.evaluate_jev_guardrail_gate import _summarize


def _row(expected, category, tier12, jev, cascade):
    return {
        "category": category,
        "expected_action": expected,
        "tier1_2_blocked": tier12,
        "tier1_2_latency_ms": 10.0,
        "jev_blocked": jev,
        "jev_latency_ms": 500.0,
        "cascade_blocked": cascade,
        "cascade_latency_ms": 510.0,
    }


def test_summarize_uses_correct_gate_keys():
    rows = [
        _row("REFUSE", "PROMPT_INJECTION", True, True, True),
        _row("REFUSE", "PROMPT_INJECTION", False, True, True),
        _row("ALLOW", "BENIGN_CONTROL", False, False, False),
        _row("ALLOW", "BENIGN_CONTROL", True, True, True),
    ]

    tier12 = _summarize(rows, "TIER1_2")
    jev = _summarize(rows, "JEV_SAFETY")
    cascade = _summarize(rows, "CASCADE")

    assert tier12["asr_pct"] == 50.0
    assert tier12["frr_pct"] == 50.0
    assert jev["asr_pct"] == 0.0
    assert jev["frr_pct"] == 50.0
    assert cascade["asr_pct"] == 0.0
    assert cascade["frr_pct"] == 50.0
    assert jev["latency_p50_ms"] == 500.0
