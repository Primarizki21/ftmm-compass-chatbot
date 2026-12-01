from scripts.evaluate_jev_router import SIX_CLASSES, evaluate


def test_evaluate_computes_accuracy_confusion_and_fallback():
    traces = [
        {
            "expected": "CHAT_ONLY",
            "predicted": "CHAT_ONLY",
            "latency_ms": 10.0,
            "cost_usd": 0.1,
            "is_fallback": False,
        },
        {
            "expected": "SKS_CALCULATION",
            "predicted": "REGULATION_SOP",
            "latency_ms": 20.0,
            "cost_usd": 0.2,
            "is_fallback": False,
        },
        {
            "expected": "REGULATION_SOP",
            "predicted": "FALLBACK_ALL",
            "latency_ms": 30.0,
            "cost_usd": 0.0,
            "is_fallback": True,
        },
    ]

    result = evaluate(traces, SIX_CLASSES)

    assert result["n"] == 3
    assert result["accuracy"] == 0.3333
    assert result["confusion"]["SKS_CALCULATION"]["REGULATION_SOP"] == 1
    assert result["fallback_rate"] == 0.3333
    assert result["total_cost_usd"] == 0.3
    assert result["latency_p50_ms"] == 20.0
