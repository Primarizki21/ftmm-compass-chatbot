import pytest

from scripts.analyze_cag_regulation_stratified import category_rows, paired_bootstrap
from scripts.evaluate_cag_regulation_stratified import (
    build_cag_prompt,
    expected_regulation_ids,
    normalize_usage,
    select_items,
)


def test_normalize_usage_supports_deepseek_and_openai_cache_fields():
    deepseek = normalize_usage(
        {
            "prompt_tokens": 100,
            "completion_tokens": 20,
            "prompt_cache_hit_tokens": 75,
            "prompt_cache_miss_tokens": 25,
        }
    )
    assert deepseek == {
        "prompt_tokens": 100,
        "completion_tokens": 20,
        "cache_hit_tokens": 75,
        "cache_miss_tokens": 25,
    }

    openai = normalize_usage(
        {
            "prompt_tokens": 200,
            "completion_tokens": 10,
            "prompt_tokens_details": {"cached_tokens": 150},
        }
    )
    assert openai["cache_hit_tokens"] == 150
    assert openai["cache_miss_tokens"] == 50


def test_expected_regulation_ids_parse_comma_and_braces():
    valid = {f"akademik_{i}" for i in range(1, 20)}
    assert expected_regulation_ids({"source_id": "4,11,13"}, valid) == [
        "akademik_11",
        "akademik_13",
        "akademik_4",
    ]
    assert expected_regulation_ids({"source_id": "{3} {4}"}, valid) == [
        "akademik_3",
        "akademik_4",
    ]


def test_select_items_filters_and_samples_deterministically():
    items = [
        {"id": str(i), "source_type": "Regulasi Akademik"} for i in range(5)
    ] + [
        {"id": f"s{i}", "source_type": "SOP Layanan"} for i in range(3)
    ] + [
        {"id": "c1", "source_type": "Silabus Wajib"},
    ]
    selected = select_items(
        items,
        ["Regulasi Akademik", "SOP Layanan"],
        sample_per_type=2,
        seed=42,
        limit=None,
    )
    assert len(selected) == 4
    assert {item["source_type"] for item in selected} == {
        "Regulasi Akademik",
        "SOP Layanan",
    }
    repeat = select_items(
        items,
        ["Regulasi Akademik", "SOP Layanan"],
        sample_per_type=2,
        seed=42,
        limit=None,
    )
    assert [item["id"] for item in selected] == [item["id"] for item in repeat]


def test_build_cag_prompt_contains_every_chunk():
    chunks = ["chunk-a", "chunk-b", "chunk-c"]
    prompt = build_cag_prompt(chunks)
    assert "chunk-a" in prompt
    assert "chunk-b" in prompt
    assert "chunk-c" in prompt
    assert prompt.count("[KORPUS REGULASI LENGKAP]") == 1


def test_category_rows_and_paired_bootstrap():
    rows = [
        {
            "source_type": "Regulasi Akademik",
            "architectures": {
                "Pure CAG": {"fact_recall": 0.8, "semantic_sim": 0.9, "total_latency_ms": 100.0},
                "Pure RAG": {"fact_recall": 0.6, "semantic_sim": 0.8, "total_latency_ms": 80.0},
            },
        },
        {
            "source_type": "Regulasi Akademik",
            "architectures": {
                "Pure CAG": {"fact_recall": 0.7, "semantic_sim": 0.85, "total_latency_ms": 120.0},
                "Pure RAG": {"fact_recall": 0.6, "semantic_sim": 0.8, "total_latency_ms": 90.0},
            },
        },
        {
            "source_type": "SOP Layanan",
            "architectures": {
                "Pure CAG": {"fact_recall": 0.5, "semantic_sim": 0.7, "total_latency_ms": 110.0},
                "Pure RAG": {"fact_recall": 0.4, "semantic_sim": 0.7, "total_latency_ms": 100.0},
            },
        },
    ]
    categories = {row["source_type"]: row for row in category_rows(rows)}
    assert categories["Regulasi Akademik"]["n"] == 2
    assert categories["Regulasi Akademik"]["delta_fact_pp"] == pytest.approx(15.0)
    stats = paired_bootstrap(rows, "fact_recall", iterations=200)
    assert stats["cag_wins"] == 3
    assert stats["rag_wins"] == 0
    assert stats["mean_delta"] > 0
