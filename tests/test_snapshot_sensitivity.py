import csv
import json
from unittest.mock import MagicMock, patch

from scripts import evaluate_holistic_gt_master as ev


def test_model_snapshot_recorded_in_all_outputs(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENCODE_MODEL_SNAPSHOT", "1214")

    item = {
        "id": "T1",
        "question": "Apa isi silabus TSD101?",
        "answer": "TSD101 Kalkulus 1 berbobot 3 SKS.",
        "source_id": "TSD101",
        "source_type": "Silabus Wajib",
    }

    gate = MagicMock()
    gate.check.return_value = MagicMock(is_ood=False, ood_score=0.1)
    decider = MagicMock()
    decider.decide.return_value = MagicMock(
        category=MagicMock(value="COURSE_DISCOVERY"),
        confidence=0.99,
        latency_ms=1.0,
    )
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        {
            "course": {"course_id": "TSD101", "kode_mk": "TSD101", "nama_mk": "Kalkulus 1"},
            "chunk": "",
        }
    ]
    engine = MagicMock()
    engine.generate_answer.return_value = MagicMock(
        answer="TSD101 Kalkulus 1 berbobot 3 SKS.",
        generation_latency_ms=1.0,
        retrieval_latency_ms=1.0,
        total_latency_ms=2.0,
        tokens_generated=5,
    )
    ollama = MagicMock()
    ollama.embed.return_value = {"embeddings": [[1.0, 0.0]]}

    with (
        patch.object(ev, "Tier2SemanticGate", return_value=gate),
        patch.object(ev, "System1Decider", return_value=decider),
        patch.object(ev, "CourseRetriever", return_value=retriever),
        patch.object(ev, "UnifiedChatEngine", return_value=engine),
        patch.object(ev, "get_ollama_client", return_value=ollama),
        patch.object(ev, "get_gpu_vram_mib", return_value=0.0),
        patch.object(ev, "get_wsl2_swap_stats", return_value={"swap_used_mib": 0.0}),
    ):
        results, _ = ev.evaluate_dataset(
            [item],
            tmp_path,
            ["Hybrid"],
            model_name="deepseek-v4.1-flash",
            embed_model_name="nomic-embed-text-v2-moe",
            reuse_exp025_hybrid=False,
        )

    assert results["model_snapshot"] == "1214"
    saved = json.loads((tmp_path / "benchmark_results.json").read_text())
    assert saved["model_snapshot"] == "1214"
    with open(tmp_path / "benchmark_metrics.csv", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["model_snapshot"] == "1214"
    assert "snapshot `1214`" in (tmp_path / "benchmark_summary.md").read_text()
    assert "snapshot `1214`" in (tmp_path / "README.md").read_text()
