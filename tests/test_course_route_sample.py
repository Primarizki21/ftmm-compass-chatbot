import json
from collections import Counter
from pathlib import Path

from scripts.evaluate_course_route_sample import build_course_sample

ROOT = Path(__file__).resolve().parents[1]


def _load():
    gt = json.loads((ROOT / "data/ground_truth/gt_master.json").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / "data/courses_catalog.json").read_text(encoding="utf-8"))
    return gt, catalog


def test_course_sample_is_deterministic_and_balanced():
    gt, catalog = _load()
    first, meta = build_course_sample(gt, catalog, seed=20261204)
    second, _ = build_course_sample(gt, catalog, seed=20261204)

    assert [item["id"] for item in first] == [item["id"] for item in second]
    assert len(first) == 100
    assert Counter(item["prodi"] for item in first) == meta["prodi_counts"]
    assert all(count == 20 for count in meta["prodi_counts"].values())
    assert Counter(item["source_type"] for item in first) == meta["source_counts"]
    assert len({item["id"] for item in first}) == 100


def test_course_sample_rows_resolve_to_one_catalog_course():
    gt, catalog = _load()
    sample, meta = build_course_sample(gt, catalog)
    by_code = {}
    for course in catalog:
        by_code.setdefault(course["kode_mk"], []).append(course)

    for item in sample:
        matches = [
            course
            for course in by_code[item["source_id"]]
            if course["program_studi"] == item["prodi"]
        ]
        assert len(matches) == 1
        assert matches[0]["nama_mk"]
        assert item["mapping_basis"] in {"question", "unique_code"}

    assert meta["allocation"]["Teknik Industri"]["pilihan"] == 0
