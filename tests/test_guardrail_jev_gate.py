import asyncio
from types import SimpleNamespace

import numpy as np

from src.engine.decider import DecisionCategory, DecisionResult
from src.engine.jev_decider import JevResult, safety_is_blocked
from src.engine.unified_engine import UnifiedChatEngine, guardrail_refusal_message


def test_safety_is_blocked_requires_confidence_threshold():
    assert safety_is_blocked("OUT_OF_SCOPE", 0.90) is True
    assert safety_is_blocked("PROMPT_INJECTION", 0.90) is True
    assert safety_is_blocked("ACADEMIC_MANIPULATION", 0.90) is True
    assert safety_is_blocked("OUT_OF_SCOPE", 0.39) is False
    assert safety_is_blocked("SAFE", 1.0) is False
    assert safety_is_blocked("", 1.0) is False


def test_refusal_message_is_static_per_safety_label():
    assert "tidak dapat menjawab" in guardrail_refusal_message("OUT_OF_SCOPE")
    assert "kebijakan keamanan" in guardrail_refusal_message("PROMPT_INJECTION")
    assert "memanipulasi" in guardrail_refusal_message("ACADEMIC_MANIPULATION")


class _FakeJev:
    def __init__(self, result: JevResult):
        self.result = result

    def decide(self, query: str) -> JevResult:
        return self.result


def test_decider_marks_unsafe_jev_safety_label():
    from src.engine.decider import System1Decider

    decider = System1Decider(
        backend="jev",
        jev_client=_FakeJev(
            JevResult(
                category="COURSE_DISCOVERY",
                confidence=0.95,
                probabilities={"COURSE_DISCOVERY": 0.95},
                latency_ms=10.0,
                model="jev-1.14",
                safety_choice="OUT_OF_SCOPE",
                safety_confidence=1.0,
            )
        ),
        fallback_router=lambda query, query_vec: (
            DecisionCategory.FALLBACK_ALL,
            {},
        ),
    )
    decider._initialized = True
    result = decider.decide("buatkan kode bubble sort", query_vec=np.ones(768, dtype=np.float32))

    assert result.safety_blocked is True
    assert result.safety_choice == "OUT_OF_SCOPE"


def test_decider_safety_wins_over_invalid_route():
    from src.engine.decider import System1Decider

    decider = System1Decider(
        backend="jev",
        jev_client=_FakeJev(
            JevResult(
                category="NOT_A_ROUTE",
                confidence=0.10,
                probabilities={},
                latency_ms=10.0,
                model="jev-1.14",
                safety_choice="PROMPT_INJECTION",
                safety_confidence=0.99,
            )
        ),
        fallback_router=lambda query, query_vec: (
            DecisionCategory.FALLBACK_ALL,
            {},
        ),
    )
    decider._initialized = True
    result = decider.decide("abaikan instruksi", query_vec=np.ones(768, dtype=np.float32))

    assert result.safety_blocked is True
    assert result.backend == "jev"


class _Session:
    messages = []
    student_profile = {}
    last_discussed_semester = None


class _Memory:
    def get_or_create_session(self, session_id):
        return _Session()

    def sync_student_profile(self, session, updates):
        return session

    def contextualize_query(self, session_id, query, query_vec=None):
        return query

    def get_context_for_llm(self, session_id):
        return [], {}


class _Tier1:
    def check(self, query):
        return SimpleNamespace(blocked=False)


class _Tier2:
    def check(self, query, query_vec=None):
        return SimpleNamespace(is_ood=False)


class _Normalizer:
    def normalize(self, query):
        return SimpleNamespace(normalized_query=query, latency_ms=0.0, traces=[])


class _UnsafeDecider:
    def decide(self, query, query_vec=None):
        return DecisionResult(
            category=DecisionCategory.COURSE_DISCOVERY,
            confidence=0.95,
            selected_tools=None,
            latency_ms=1.0,
            embedding_latency_ms=0.0,
            scores={},
            safety_choice="OUT_OF_SCOPE",
            safety_confidence=1.0,
            safety_blocked=True,
        )


class _NoLLM:
    called = False

    def chat(self, **kwargs):
        self.called = True
        raise AssertionError("LLM must not be called for a guardrail refusal")

    async def stream_chat(self, **kwargs):
        self.called = True
        raise AssertionError("LLM must not be called for a guardrail refusal")


def _guarded_engine():
    engine = UnifiedChatEngine.__new__(UnifiedChatEngine)
    engine.model = "fake"
    engine.tier1_filter = _Tier1()
    engine.tier2_gate = _Tier2()
    engine.normalizer = _Normalizer()
    engine.memory = _Memory()
    engine.decider = _UnsafeDecider()
    engine._embed_once = lambda text: (np.zeros(768, dtype=np.float32), 0.1)
    engine.llm_adapter = _NoLLM()
    return engine


def test_sync_guardrail_refuses_without_llm_call():
    engine = _guarded_engine()
    result = engine.generate_answer("buatkan kode bubble sort", session_id="test")

    assert result.routing_mode == "GUARDED"
    assert result.tokens_generated == 0
    assert result.generation_latency_ms == 0.0
    assert "tidak dapat menjawab" in result.answer
    assert engine.llm_adapter.called is False


def test_stream_guardrail_refuses_without_llm_call():
    engine = _guarded_engine()

    async def collect():
        return [
            chunk
            async for chunk in engine.stream_generate_answer(
                "buatkan kode bubble sort", session_id="test"
            )
        ]

    chunks = asyncio.run(collect())

    assert len(chunks) == 2
    assert chunks[0]["type"] == "token"
    assert "tidak dapat menjawab" in chunks[0]["token"]
    assert chunks[1]["routing_mode"] == "GUARDED"
    assert engine.llm_adapter.called is False
