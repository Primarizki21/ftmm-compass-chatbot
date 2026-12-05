import pytest

from src.engine.jev_decider import JEV_ROUTE_CRITERIA
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate

FALSE_REFUSALS = [
    "Bu, apakah boleh makan atau minum saat kuliah luring?",
    "Pak, kalau saya sakit saat ujian apakah bisa dapat ujian susulan?",
    "Bu, kalau saya mau legalisir KHS atau ambil transkrip nilai, prosedurnya bagaimana?",
    "Bu, instansi PKL saya tiba-tiba membatalkan. Apa yang harus saya lakukan agar tetap bisa PKL semester ini?",
    "Bu, jika saya ingin pindah tempat PKL di tengah jalan, apakah laporan dan logbook harus diulang dari awal?",
]


@pytest.fixture(scope="module")
def gate():
    instance = Tier2SemanticGate()
    instance.initialize()
    return instance


@pytest.mark.parametrize("query", FALSE_REFUSALS)
def test_previously_false_refused_regulation_queries_are_in_scope(gate, query):
    result = gate.check(query)
    assert not result.is_ood, result.reason


def test_jev_criteria_prioritize_regulation_for_mbkm_and_support_services():
    regulation = JEV_ROUTE_CRITERIA["REGULATION_SOP"].lower()
    sks = JEV_ROUTE_CRITERIA["SKS_CALCULATION"].lower()

    assert "mbkm" in regulation
    assert "capstone" in regulation
    assert "pkl" in regulation
    assert "mbkm" in sks
    assert "regulation_sop" in sks
