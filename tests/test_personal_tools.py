import asyncio
from types import SimpleNamespace

import numpy as np

from src.engine.tools.personal_tools import (
    PersonalIntentRouter,
    build_personal_response,
)
from src.engine.unified_engine import UnifiedChatEngine


def test_personal_intent_router_uses_threshold_and_margin():
    router = PersonalIntentRouter(embed_model="test")
    router.threshold = 0.6
    router.contrast_margin = 0.1
    router.margin_threshold = 0.05
    router._exemplars = {
        "sks_summary": np.array([[1.0, 0.0]], dtype=np.float32),
        "weekly_schedule": np.array([[0.0, 1.0]], dtype=np.float32),
        "polling_votes": np.array([[-1.0, 0.0]], dtype=np.float32),
        "active_plan": np.array([[0.0, -1.0]], dtype=np.float32),
    }
    router._non_personal = np.zeros((1, 2), dtype=np.float32)
    assert router.classify(np.array([1.0, 0.0], dtype=np.float32)) == "sks_summary"
    assert router.classify(np.array([1.0, 1.0], dtype=np.float32)) is None
    assert router.classify(None) is None
    router._non_personal = np.array([[1.0, 0.0]], dtype=np.float32)
    assert router.classify(np.array([1.0, 0.0], dtype=np.float32)) is None
    router._exemplars = {
        label: exemplar * 0.5 for label, exemplar in router._exemplars.items()
    }
    router._non_personal = np.zeros((1, 2), dtype=np.float32)
    assert router.classify(np.array([1.0, 0.0], dtype=np.float32)) is None


def test_personal_formatters_handle_real_and_empty_data():
    profile = {
        "program_studi": "Teknologi Sains Data",
        "semester_saat_ini": 5,
        "target_kelulusan_semester": 7,
        "minat_fokus": ["Kecerdasan Buatan"],
    }
    context = {
        "stats": {
            "sks_completed": 90,
            "sks_target": 144,
            "completion_percentage": 62.5,
            "sks_planned": 9,
            "courses_planned": 3,
            "current_semester": 5,
            "gpa": 3.6,
            "predicate": "Dengan Pujian (Cumlaude)",
        },
        "active_plan": {
            "id": "plan-1",
            "name": "Rencana Utama",
            "status": "active",
            "target_graduation_semester": 7,
            "items": [
                {
                    "code": "TSD301",
                    "name": "Data Mining",
                    "credits": 3,
                    "semester": 5,
                    "type": "Wajib",
                    "parity": "odd",
                    "planning_status": "planned",
                }
            ],
        },
        "polling_period": None,
        "polling_votes": [],
        "schedule_status": "Jadwal masih dalam proses",
        "schedule": [],
    }

    answer, action, widget = build_personal_response("sks_summary", context, profile)
    assert action == "PERSONAL_SKS"
    assert "90 dari 144 SKS" in answer
    assert "3 mata kuliah" in answer
    assert widget["type"] == "sks_summary"
    assert widget["data"]["sks_planned"] == 9

    answer, action, widget = build_personal_response("weekly_schedule", context, profile)
    assert action == "PERSONAL_SCHEDULE"
    assert "Belum ada jadwal" in answer
    assert widget["data"]["items"] == []

    answer, action, widget = build_personal_response("polling_votes", context, profile)
    assert action == "PERSONAL_POLLING"
    assert "Tidak ada periode polling" in answer
    assert widget["data"] == {"period": None, "votes": []}

    answer, action, widget = build_personal_response("active_plan", context, profile)
    assert action == "PERSONAL_PLAN"
    assert widget["data"]["plan"]["name"] == "Rencana Utama"
    assert widget["data"]["plan"]["total_credits"] == 3
    assert widget["data"]["plan"]["target_semester"] == 7


class _FakeMemory:
    def __init__(self):
        self.turns = []

    def get_or_create_session(self, session_id):
        return SimpleNamespace(messages=[], student_profile={})

    def sync_student_profile(self, session, updates):
        if updates:
            session.student_profile.update(updates)
        return session

    def contextualize_query(self, session_id, query, query_vec=None):
        return query

    def add_turn(self, session_id, query, answer):
        self.turns.append((query, answer))

    def get_context_for_llm(self, session_id):
        return [], {
            "program_studi": "Teknologi Sains Data",
            "semester_saat_ini": 5,
            "minat_fokus": ["Kecerdasan Buatan"],
        }


class _FakeTier1:
    blocked = False

    def check(self, query):
        return SimpleNamespace(blocked=False)


class _FakeNormalizer:
    def normalize(self, query):
        return SimpleNamespace(normalized_query=query, latency_ms=0.0, traces=[])


class _FakeRouter:
    def classify(self, query_vec):
        return "sks_summary"


class _NoLLM:
    def __init__(self):
        self.called = False

    def chat(self, **kwargs):
        self.called = True
        raise AssertionError("LLM must not be called for personal data")


def _personal_engine():
    engine = UnifiedChatEngine.__new__(UnifiedChatEngine)
    engine.tier1_filter = _FakeTier1()
    engine.normalizer = _FakeNormalizer()
    engine.memory = _FakeMemory()
    engine.personal_intent_router = _FakeRouter()
    engine.llm_adapter = _NoLLM()
    engine._embed_once = lambda text: (np.zeros(768, dtype=np.float32), 0.1)
    return engine


def test_personal_engine_bypasses_llm_and_returns_widget():
    engine = _personal_engine()
    context = {
        "stats": {
            "sks_completed": 90,
            "sks_target": 144,
            "completion_percentage": 62.5,
            "sks_planned": 0,
            "courses_planned": 0,
            "current_semester": 5,
            "gpa": 3.6,
            "predicate": "Dengan Pujian (Cumlaude)",
        }
    }
    result = engine.generate_answer(
        "berapa sks yang sudah saya tempuh?",
        session_id="personal-test",
        student_profile={"program_studi": "Teknologi Sains Data", "semester_saat_ini": 5},
        personal_context=context,
    )
    assert result.routing_mode == "DIRECT"
    assert result.tokens_generated == 0
    assert result.metadata["action_type"] == "PERSONAL_SKS"
    assert result.metadata["widget_payload"]["type"] == "sks_summary"
    assert "0 SKS direncanakan" in result.answer
    assert engine.llm_adapter.called is False


def test_personal_stream_done_includes_widget_payload():
    engine = _personal_engine()
    context = {
        "stats": {
            "sks_completed": 90,
            "sks_target": 144,
            "completion_percentage": 62.5,
            "sks_planned": 0,
            "courses_planned": 0,
            "current_semester": 5,
            "gpa": 3.6,
            "predicate": "Dengan Pujian (Cumlaude)",
        }
    }

    async def collect():
        return [
            chunk
            async for chunk in engine.stream_generate_answer(
                "berapa sks yang sudah saya tempuh?",
                session_id="personal-stream-test",
                personal_context=context,
            )
        ]

    chunks = asyncio.run(collect())
    assert len(chunks) == 2
    assert chunks[0]["type"] == "token"
    assert chunks[1]["type"] == "done"
    assert chunks[1]["widget_payload"]["type"] == "sks_summary"
    assert chunks[1]["routing_mode"] == "DIRECT"
    assert engine.llm_adapter.called is False
