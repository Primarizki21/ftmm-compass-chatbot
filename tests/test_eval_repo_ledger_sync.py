import csv
import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
HEADER = [
    "run",
    "jenis",
    "tanggal",
    "commit",
    "provider",
    "model",
    "metode",
    "top_k",
    "embedding",
    "corpus_hash",
    "dataset",
    "penilaian",
    "kelompok",
    "n",
    "hit_at_1",
    "hit_at_k",
    "mrr",
    "ndcg",
    "bert_f1",
    "rouge_l_f1",
    "latensi_p50_ms",
    "latensi_p95_ms",
    "ttft_p50_ms",
    "total_p95_ms",
    "dataset_hash",
    "arsip_drive",
]


def test_sync_eval_repo_ledger(tmp_path: Path):
    eval_repo = tmp_path / "eval"
    (eval_repo / "docs" / "ledger").mkdir(parents=True)
    (eval_repo / "results" / "retrieval" / "dense-uid").mkdir(parents=True)

    row = {key: "" for key in HEADER}
    row.update(
        {
            "run": "dense-uid",
            "jenis": "retrieval",
            "commit": "abc123",
            "metode": "Dense",
            "top_k": "5",
            "embedding": "nomic",
            "corpus_hash": "corpus",
            "dataset": "ir_eval",
            "penilaian": "uid",
            "kelompok": "semua",
            "n": "2",
            "hit_at_1": "0.5",
            "hit_at_k": "1.0",
            "mrr": "0.75",
            "ndcg": "0.8",
            "latensi_p50_ms": "10",
            "latensi_p95_ms": "20",
            "dataset_hash": "dataset",
        }
    )
    with (eval_repo / "docs" / "ledger" / "runs.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerow(row)
    (eval_repo / "results" / "retrieval" / "dense-uid" / "run.json").write_text(
        json.dumps({"commit": "abc123", "n_unit": 2}), encoding="utf-8"
    )
    subprocess.run(["git", "init"], cwd=eval_repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "--allow-empty", "-m", "init"],
        cwd=eval_repo,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "remote", "add", "origin", "https://example.invalid/repo.git"],
        cwd=eval_repo,
        check=True,
        capture_output=True,
    )

    out = tmp_path / "out"
    subprocess.run(
        [
            sys.executable,
            str(PROJECT / "scripts" / "sync_eval_repo_ledger.py"),
            "--eval-repo",
            str(eval_repo),
            "--output-dir",
            str(out),
        ],
        check=True,
        capture_output=True,
    )

    metrics = list(
        csv.DictReader((out / "benchmark_metrics.csv").open(encoding="utf-8"))
    )
    assert metrics[0]["run"] == "dense-uid"
    assert metrics[0]["hit@5"] == "1.0"
    results = json.loads((out / "benchmark_results.json").read_text(encoding="utf-8"))
    assert results["source_head"]
    assert results["manifests"]["dense-uid"]["n_unit"] == 2
    assert "Dense" in (out / "benchmark_summary.md").read_text(encoding="utf-8")
