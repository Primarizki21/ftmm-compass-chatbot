import numpy as np
import pytest

from src.engine.decider import DecisionCategory
from src.engine.fallback_router import route_with_retrieval


class FakeCourseRetriever:
    def __init__(self, score: float):
        self.score = score

    def retrieve_by_vector(self, query_vec, top_k=1):
        return [{"score": self.score}]


class FakeRegulationRetriever:
    def __init__(self, score: float):
        self.score = score

    def retrieve(self, query, top_k=1, query_vec=None):
        return [{"score": self.score}]


@pytest.mark.parametrize(
    ("course_score", "regulation_score", "expected"),
    [
        (0.70, 0.42, DecisionCategory.COURSE_DISCOVERY),
        (0.32, 0.52, DecisionCategory.REGULATION_SOP),
        (0.50, 0.49, DecisionCategory.FALLBACK_ALL),
        (0.30, 0.30, DecisionCategory.FALLBACK_ALL),
    ],
)
def test_route_with_retrieval_uses_score_margin(course_score, regulation_score, expected):
    category, scores = route_with_retrieval(
        "query",
        np.ones(768, dtype=np.float32),
        course_retriever=FakeCourseRetriever(course_score),
        regulation_retriever=FakeRegulationRetriever(regulation_score),
    )

    assert category == expected
    assert scores == {
        "retrieval_course": course_score,
        "retrieval_regulation": regulation_score,
    }


def test_route_with_retrieval_abstains_on_index_failure():
    class BrokenRetriever:
        def retrieve_by_vector(self, *args, **kwargs):
            raise FileNotFoundError("index missing")

    category, scores = route_with_retrieval(
        "query", np.ones(768, dtype=np.float32), course_retriever=BrokenRetriever()
    )

    assert category == DecisionCategory.FALLBACK_ALL
    assert scores == {}
