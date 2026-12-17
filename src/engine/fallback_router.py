"""Retrieval-grounded fallback when the Jev decision service is unavailable.

Threshold provenance: docs/THRESHOLD_JUSTIFICATION.md.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

from src.engine.decider import DecisionCategory

logger = logging.getLogger(__name__)

COURSE_SCORE_MIN = 0.55
REGULATION_SCORE_MIN = 0.38
SCORE_MARGIN = 0.03

# Calibrated on the regulation stratum and a syllabus sample; recalibrate when
# corpus, embedding model, or index changes.
def route_with_retrieval(
    query: str,
    query_vec: np.ndarray,
    course_retriever: Any | None = None,
    regulation_retriever: Any | None = None,
) -> tuple[DecisionCategory, dict[str, float]]:
    try:
        if course_retriever is None:
            from src.knowledge.retriever import get_course_retriever

            course_retriever = get_course_retriever()
        if regulation_retriever is None:
            from src.knowledge.regulation_retriever import get_regulation_retriever

            regulation_retriever = get_regulation_retriever()

        course_hits = course_retriever.retrieve_by_vector(query_vec, top_k=1)
        regulation_hits = regulation_retriever.retrieve(query, top_k=1, query_vec=query_vec)
        course_score = float(course_hits[0]["score"]) if course_hits else 0.0
        regulation_score = float(regulation_hits[0]["score"]) if regulation_hits else 0.0
    except Exception as exc:
        logger.warning("Retrieval fallback failed (%s); using all tools.", exc)
        return DecisionCategory.FALLBACK_ALL, {}

    scores = {
        "retrieval_course": course_score,
        "retrieval_regulation": regulation_score,
    }
    if course_score >= COURSE_SCORE_MIN and course_score > regulation_score + SCORE_MARGIN:
        return DecisionCategory.COURSE_DISCOVERY, scores
    if regulation_score >= REGULATION_SCORE_MIN and regulation_score > course_score:
        return DecisionCategory.REGULATION_SOP, scores
    return DecisionCategory.FALLBACK_ALL, scores
