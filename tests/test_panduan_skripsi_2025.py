import json
import os

import numpy as np

from src.engine.base import get_ollama_client
from src.engine.normalizer import get_academic_normalizer
from src.knowledge.regulation_retriever import get_regulation_retriever

META = "data/faiss/ftmm_regulations_meta.json"


def _retrieve(query: str, top_k: int = 3):
    normalized = get_academic_normalizer().normalize(query).normalized_query
    model = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
    resp = get_ollama_client().embed(model=model, input=normalized, keep_alive=-1)
    vec = np.array(resp["embeddings"][0], dtype=np.float32)
    vec /= max(float(np.linalg.norm(vec)), 1e-9)
    return get_regulation_retriever().retrieve(normalized, top_k=top_k, query_vec=vec)


def test_index_contains_2025_guide_chunks():
    meta = json.loads(open(META, encoding="utf-8").read())
    new_ids = [
        r["id"]
        for r in meta["regulations"]
        if str(r.get("id", "")).startswith("skripsi_panduan_skripsi_2025_")
    ]
    assert len(new_ids) == 6
    assert meta["total"] == len(meta["regulations"]) == len(meta["chunks"])


def test_semhas_maps_to_official_term_sidang_skripsi():
    n = get_academic_normalizer().normalize("setelah sempro boleh langsung semhas?").normalized_query
    assert "Seminar Proposal" in n and "Sidang Skripsi" in n


def test_sempro_query_retrieves_10_week_rule():
    hits = _retrieve("setelah sempro boleh langsung semhas?")
    assert hits and hits[0]["score"] >= 0.55
    assert hits[0]["regulation"]["topic"] == "skripsi"
    top3 = " ".join(h["chunk"].lower() for h in hits[:3])
    assert "10 minggu" in top3 and "sidang skripsi" in top3


def test_cag_normalization_maps_semhas_to_official_term():
    from src.engine.unified_engine import _normalize_cag_query

    note, user = _normalize_cag_query("semhas itu apa", "Sidang Skripsi itu apa")
    assert user == "Sidang Skripsi itu apa"
    assert "Sidang Skripsi" in note
    assert "semhas" not in note.lower() and "seminar hasil" not in note.lower()
    assert _normalize_cag_query("aturan wisuda", "aturan wisuda") == ("", "aturan wisuda")


def test_retrieval_min_bimbingan_and_revisi():
    bimbingan = " ".join(h["chunk"].lower() for h in _retrieve("minimal bimbingan untuk sidang skripsi berapa kali?"))
    assert "12 kali" in bimbingan
    revisi = " ".join(h["chunk"].lower() for h in _retrieve("kapan batas revisi proposal setelah seminar proposal?"))
    assert "21 hari" in revisi
