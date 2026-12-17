import json
from pathlib import Path

from scripts.evaluate_retriever_parameter_sensitivity import ir_metrics, rrf_ranking
from src.engine.unified_engine import REGULATION_CHUNK_SCORE_MIN
from src.knowledge.hybrid_retriever import HybridCourseRetriever

ARTIFACT = Path("docs/exp-061_retriever_parameter_sensitivity/benchmark_results.json")


def test_rrf_ranking_combines_dense_and_sparse():
    dense = [1, 2, 3]
    sparse = [3, 1, 4]
    ranked = rrf_ranking(dense, sparse, k_rrf=60, weight_dense=1.0, weight_sparse=1.0, top_k=3)
    assert ranked[0] == 1
    assert set(ranked) == {1, 3, 2}


def test_ir_metrics_counts_hit_and_mrr():
    metrics = ir_metrics(["a", "b", "c"], ["c"])
    assert metrics["hit@1"] == 0.0
    assert metrics["hit@3"] == 1.0
    assert metrics["mrr"] == 1.0 / 3.0


def test_retriever_defaults_match_calibration_artifact():
    assert REGULATION_CHUNK_SCORE_MIN == 0.38
    defaults = HybridCourseRetriever.retrieve_hybrid_rrf.__defaults__
    assert defaults is not None
    assert 10 in defaults
    if not ARTIFACT.exists():
        return
    results = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    assert results["course_rrf_k_cv"]["selected_per_fold"] == [10, 10, 10, 10, 10]
    assert results["regulation_selected_cutoff"] == 0.38
    assert results["course_rrf_k_cv"]["selected_validation_hit3_pct"] > results["course_rrf_k_cv"]["production_validation_hit3_pct"]
    assert results["regulation_cutoff_cv"]["selected_validation_hit3_pct"] > results["regulation_cutoff_cv"]["production_validation_hit3_pct"]
