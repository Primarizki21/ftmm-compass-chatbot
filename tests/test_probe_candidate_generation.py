from scripts.generate_probe_candidates import clean_candidate, select_seeds


def _row(item_id: str, label: str) -> dict:
    return {"id": item_id, "query": f"question {item_id}", "label": label}


def test_select_seeds_fills_each_class_to_the_target():
    rows = [_row(str(i), "A") for i in range(12)] + [_row(f"b{i}", "B") for i in range(25)]

    seeds = select_seeds(rows, target=20)

    assert sum(1 for row in seeds if row["label"] == "A") == 8
    assert sum(1 for row in seeds if row["label"] == "B") == 0


def test_select_seeds_is_deterministic_and_sorted_by_id():
    rows = [_row("c", "A"), _row("a", "A"), _row("b", "A")]

    seeds = select_seeds(rows, target=5)

    assert [row["id"] for row in seeds] == ["a", "b"]


def test_clean_candidate_strips_labels_and_rejects_duplicates():
    seed = "Berapa SKS mata kuliah TNM101?"

    assert clean_candidate('Question: "Berapa beban SKS TNM101?"', seed) == "Berapa beban SKS TNM101?"
    assert clean_candidate(seed, seed) is None
    assert clean_candidate("   ", seed) is None
    assert clean_candidate("pendek", seed) is None
