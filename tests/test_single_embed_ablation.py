import numpy as np

from scripts.evaluate_single_embed_ablation import CONSUMERS, measure, summarise


def _fake_embed(text: str) -> np.ndarray:
    return np.array([len(text), 1.0], dtype=np.float32)


def test_measure_records_one_and_three_call_paths():
    rows = measure(["a", "bb", "ccc"], _fake_embed, progress=False)

    assert len(rows) == 3
    assert all(row["vector_equal"] for row in rows)
    assert all(row["separate_ms"] >= 0.0 and row["shared_ms"] >= 0.0 for row in rows)
    assert all(row["overhead_ms"] == row["separate_ms"] - row["shared_ms"] for row in rows)


def test_summarise_reports_saved_calls_and_identical_vectors():
    rows = measure(["a", "bb"], _fake_embed, progress=False)
    summary = summarise(rows)

    assert summary["n"] == 2
    assert summary["all_vectors_equal"] is True
    assert summary["saved_calls_per_query"] == CONSUMERS - 1
    assert set(summary["overhead_ms"]) == {"mean", "p50", "p95"}
