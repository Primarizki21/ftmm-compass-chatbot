import numpy as np

from src.engine.decider import DecisionCategory, System1Decider
from src.engine.jev_decider import JevResult


class FakeJev:
    def __init__(self, result: JevResult | None = None, error: Exception | None = None):
        self.result = result
        self.error = error

    def decide(self, query: str) -> JevResult:
        if self.error is not None:
            raise self.error
        return self.result


def _decider(fake: FakeJev) -> System1Decider:
    decider = System1Decider(
        backend="jev",
        jev_client=fake,
        fallback_router=lambda query, query_vec: (
            DecisionCategory.FALLBACK_ALL,
            {"retrieval_course": 0.0, "retrieval_regulation": 0.0},
        ),
    )
    decider._initialized = True
    decider.centroid_matrix = np.zeros((6, 768), dtype=np.float32)
    decider.exemplar_matrix = None
    decider.exemplar_cat_indices = None
    return decider


def test_jev_label_maps_to_tools_and_margin():
    fake = FakeJev(
        JevResult(
            category="SKS_CALCULATION",
            confidence=0.92,
            probabilities={"SKS_CALCULATION": 0.92, "REGULATION_SOP": 0.08},
            latency_ms=10.0,
            model="jev-1.14",
        )
    )
    decider = _decider(fake)
    result = decider.decide("Berapa SKS jika IPS 3.5?", query_vec=np.ones(768, dtype=np.float32))

    assert result.category == DecisionCategory.SKS_CALCULATION
    assert result.confidence == 0.92
    assert result.margin > 0.8
    tool_names = [t["function"]["name"] for t in result.selected_tools]
    assert "calculate_sks_limit" in tool_names


def test_jev_invalid_label_uses_retrieval_fallback():
    fake = FakeJev(
        JevResult(
            category="NOT_A_ROUTE",
            confidence=0.99,
            probabilities={},
            latency_ms=10.0,
            model="jev-1.14",
        )
    )
    decider = _decider(fake)
    result = decider.decide("Berapa SKS jika IPS 3.5?", query_vec=np.ones(768, dtype=np.float32))

    assert result.category == DecisionCategory.FALLBACK_ALL
    assert result.backend == "retrieval"


def test_jev_error_routes_regulation_via_retrieval_fallback():
    decider = System1Decider(
        backend="jev",
        jev_client=FakeJev(error=TimeoutError("timeout")),
        fallback_router=lambda query, query_vec: (
            DecisionCategory.REGULATION_SOP,
            {"retrieval_course": 0.31, "retrieval_regulation": 0.54},
        ),
    )
    decider._initialized = True
    result = decider.decide("Apa prosedur legalisir transkrip?", query_vec=np.ones(768, dtype=np.float32))

    assert result.category == DecisionCategory.REGULATION_SOP
    assert result.backend == "retrieval"
    assert result.confidence == 0.54


def test_jev_error_uses_retrieval_fallback():
    decider = _decider(FakeJev(error=RuntimeError("timeout")))
    result = decider.decide("Berapa SKS jika IPS 3.5?", query_vec=np.ones(768, dtype=np.float32))

    assert result.category == DecisionCategory.FALLBACK_ALL
    assert result.backend == "retrieval"


def test_jev_error_raises_when_fallback_disabled():
    decider = _decider(FakeJev(error=RuntimeError("timeout")))
    decider.centroid_fallback = False

    try:
        decider.decide("Berapa SKS jika IPS 3.5?", query_vec=np.ones(768, dtype=np.float32))
    except RuntimeError:
        return
    raise AssertionError("Expected RuntimeError when centroid fallback is disabled")
