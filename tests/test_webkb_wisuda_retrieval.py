import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PHONE_RE = re.compile(r"(?:\+62|62|0)8\d{1,2}(?:[\s\-]\d{3,4}){2,3}|0\d{2,3}[\s\-]\d{3,4}[\s\-]\d{3,4}|\b08\d{8,11}\b")
DISTILLED = ROOT / "data/ground_truth/webkb_chunks.json"
META = ROOT / "data/faiss/ftmm_regulations_meta.json"
GT_WISUDA = ROOT / "data/ground_truth/gt_wisuda.json"


def _load_distill_module():
    spec = importlib.util.spec_from_file_location("distill_web_kb", ROOT / "scripts/distill_web_kb.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_strip_phones_keeps_email():
    module = _load_distill_module()
    text = "Hubungi Dr. X di x@unair.ac.id atau 0812-3456-7890 / 021-555-1234"
    cleaned = module.strip_phones(text)
    assert "x@unair.ac.id" in cleaned
    assert not PHONE_RE.search(cleaned)


def test_parse_wisuda_subsections():
    module = _load_distill_module()
    sample = (
        "BAB XVIII\n YUDISIUM DAN WISUDA\n\n18.1 YUDISIUM\n\nIsi yudisium.\n\n"
        "18.2 WISUDA\n\nIsi wisuda.\n\nBAB XIX LAINNYA\n\nBukan wisuda."
    )
    entries = module.parse_wisuda(sample)
    assert [e["subchapter"] for e in entries] == ["18.1", "18.2"]
    assert all(e["topic"] == "wisuda" for e in entries)


@pytest.mark.skipif(not DISTILLED.exists(), reason="webkb_chunks.json belum didistilasi")
def test_distilled_wisuda_and_staff():
    entries = json.loads(DISTILLED.read_text(encoding="utf-8"))
    wisuda = [e for e in entries if e["topic"] == "wisuda"]
    assert [e["subchapter"] for e in wisuda] == ["18.1", "18.2", "18.3", "18.4"]
    staf = [e for e in entries if e["topic"] == "profil_staf"]
    assert len(staf) == 183
    assert all(not PHONE_RE.search(e["description"]) for e in staf)
    assert sum(1 for e in staf if "@" in e["description"]) > 0


@pytest.mark.skipif(not META.exists(), reason="indeks regulasi belum dibangun")
def test_index_contains_web_and_original_topics():
    meta = json.loads(META.read_text(encoding="utf-8"))
    topics = {r["topic"] for r in meta["regulations"]}
    assert {"wisuda", "profil_staf", "dokumen_ftmm"} <= topics
    original = [r for r in meta["regulations"] if re.match(r"(skripsi|pkl|yudisium|akademik|sop)_\d+$", r["id"])]
    assert len(original) == 262
    assert meta["total"] == len(meta["regulations"]) == len(meta["chunks"])


@pytest.mark.skipif(not GT_WISUDA.exists(), reason="gt_wisuda.json belum dibuat")
def test_gt_wisuda_shape():
    gt = json.loads(GT_WISUDA.read_text(encoding="utf-8"))
    assert len(gt) == 10
    assert all(item["expected_keywords"] and item["question"] for item in gt)
