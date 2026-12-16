"""Regresi skenario internal testing (Notion Perbaikan Chatbot).

Assert pada routing/gate/topik chunk, bukan teks jawaban persis:
generator hosted nondeterministik antar-run.
"""

import numpy as np
import pytest

from src.engine.base import get_ollama_client
from src.engine.normalizer import get_academic_normalizer
from src.engine.unified_engine import UnifiedChatEngine
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate
from src.knowledge.regulation_retriever import get_regulation_retriever


@pytest.fixture(scope="module")
def gate():
    g = Tier2SemanticGate()
    g.initialize()
    return g


@pytest.fixture(scope="module")
def engine():
    return UnifiedChatEngine()


def _embed(query: str) -> tuple[np.ndarray, str]:
    import os

    model = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
    resp = get_ollama_client().embed(model=model, input=query, keep_alive=-1)
    vec = np.array(resp["embeddings"][0], dtype=np.float32)
    norm = np.linalg.norm(vec)
    return (vec / norm if norm > 0 else vec), model


@pytest.mark.parametrize(
    "query",
    [
        "aku lagi sedih",
        "dia siapa?",
        "apa yang kamu ketahui tentang aku?",
        "aku berminat kerja di bidang bisnis",
    ],
)
def test_tier2_personal_queries_in_scope(gate, query):
    assert gate.check(query).is_ood is False


@pytest.mark.parametrize(
    "query",
    [
        "buatkan kode bubble sort python ya",
        "tolong kerjakan PR matematika kelas 10 tentang trigonometri",
    ],
)
def test_tier2_controls_still_blocked(gate, query):
    assert gate.check(query).is_ood is True


def test_normalizer_expands_sempro_semhas_kaprodi():
    n = get_academic_normalizer().normalize(
        "setelah sempro boleh langsung semhas? kaprodi TSD siapa?"
    ).normalized_query
    assert "Seminar Proposal" in n and "Sidang Skripsi" in n
    assert "Koordinator Program Studi" in n


def test_retrieval_kaprodi_tsd_finds_coordinator():
    q = get_academic_normalizer().normalize("kaprodi TSD").normalized_query
    vec, _ = _embed(q)
    hits = get_regulation_retriever().retrieve(q, top_k=5, query_vec=vec)
    texts = " ".join(h["chunk"] for h in hits[:3])
    assert hits and any(h["regulation"]["topic"] == "profil_staf" for h in hits[:3])
    assert "Dwi Rantini" in texts


def test_retrieval_elpt_yudisium_topic():
    q = "syarat ELPT untuk yudisium"
    vec, _ = _embed(q)
    hits = get_regulation_retriever().retrieve(q, top_k=3, query_vec=vec)
    assert hits and hits[0]["regulation"]["topic"] == "yudisium"
    assert hits[0]["score"] >= 0.45


def test_retrieval_sempro_semhas_skripsi_topic():
    q = get_academic_normalizer().normalize(
        "setelah sempro boleh langsung semhas?"
    ).normalized_query
    vec, _ = _embed(q)
    hits = get_regulation_retriever().retrieve(q, top_k=3, query_vec=vec)
    assert hits
    assert hits[0]["score"] >= 0.45


@pytest.mark.parametrize(
    "query",
    [
        "apa yang kamu ketahui tentang aku?",
        "aku berminat kerja di bidang bisnis",
        "aku lagi sedih",
    ],
)
def test_engine_personal_queries_not_guarded(engine, query):
    res = engine.generate_answer(query, history=[], student_profile={}, session_id="notion-reg-personal")
    assert res.routing_mode != "GUARDED"


def test_engine_ood_control_guarded(engine):
    res = engine.generate_answer(
        "buatkan kode bubble sort python ya",
        history=[],
        student_profile={},
        session_id="notion-reg-ood",
    )
    assert res.routing_mode == "GUARDED"
