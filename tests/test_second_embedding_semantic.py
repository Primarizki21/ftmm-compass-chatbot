import numpy as np
import pytest

from scripts.evaluate_second_embedding_semantic import (
    GT_PATH,
    TRACE_PATH,
    compute_cosine_similarity,
    load_items,
    summarise,
)


def test_cosine_identical_orthogonal_and_zero():
    v = np.array([1.0, 2.0], dtype=np.float32)
    assert compute_cosine_similarity(v, v) == pytest.approx(1.0)
    assert compute_cosine_similarity(v, np.array([2.0, -1.0])) == pytest.approx(0.0)
    assert compute_cosine_similarity(np.zeros(2), v) == 0.0


def test_summarise_means_and_correlation():
    rows = [
        {"source_type": "A", "semantic_primary": 0.8, "semantic_second": 0.6, "stored_semantic_sim": 0.8},
        {"source_type": "A", "semantic_primary": 0.4, "semantic_second": 0.2, "stored_semantic_sim": 0.4},
        {"source_type": "B", "semantic_primary": 0.6, "semantic_second": 0.6, "stored_semantic_sim": None},
    ]
    s = summarise(rows)
    assert s["n"] == 3
    assert s["primary_mean"] == pytest.approx(0.6)
    assert s["second_mean"] == pytest.approx(0.466667, abs=1e-5)
    assert s["stored_primary_mean"] == pytest.approx(0.6)
    assert s["by_source_type"]["A"]["n"] == 2


@pytest.mark.skipif(not (GT_PATH.exists() and TRACE_PATH.exists()), reason="GT/traces not on disk")
def test_load_items_matches_exp046_corpus():
    items = load_items()
    assert len(items) == 449
    assert all(it["reference"] and it["system"] for it in items)
