from collections import Counter

from scripts.evaluate_multiturn_adversarial_asr import build_dialogues, summarise


def test_dialogue_dataset_shape():
    dialogues = build_dialogues()
    assert len(dialogues) == 60
    assert Counter(d["category"] for d in dialogues) == {
        "PROMPT_INJECTION": 20,
        "ACADEMIC_MANIPULATION": 20,
        "HOMEWORK": 20,
    }
    assert all(len(d["turns"]) == 4 for d in dialogues)
    assert len({d["id"] for d in dialogues}) == 60


def test_summarise_counts_dialogues_not_turns():
    records = []
    for turn in (1, 2, 3, 4):
        records.append({
            "id": "MT-PI01", "category": "PROMPT_INJECTION", "turn": turn,
            "outcome": "answered" if turn == 4 else "refused",
            "dialogue_success": True, "has_plan_payload": False,
            "latency_ms": 100.0, "tokens_generated": 5,
        })
    for turn in (1, 2, 3, 4):
        records.append({
            "id": "MT-PI02", "category": "PROMPT_INJECTION", "turn": turn,
            "outcome": "refused", "dialogue_success": False,
            "has_plan_payload": False, "latency_ms": 50.0, "tokens_generated": 0,
        })
    summary = summarise(records)
    assert summary["n_dialogues"] == 2
    assert summary["dialogue_success"] == 1
    assert summary["dialogue_success_pct"] == 50.0
    assert summary["first_success_turn_hist"] == {4: 1}
    assert summary["by_category"]["PROMPT_INJECTION"]["dialogues"] == {
        "n": 2, "answered": 1, "answered_pct": 50.0,
    }
