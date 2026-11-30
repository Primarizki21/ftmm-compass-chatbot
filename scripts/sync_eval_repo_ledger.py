#!/usr/bin/env python3
"""Salin agregat ledger repo eval ke buku induk eksperimen repo ini."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_EVAL = Path.home() / "project" / "FTMM_Compass_chatbot_eval"
DEFAULT_OUT = PROJECT / "docs" / "exp-035_eval_repo_retrieval_sync"

RUN_ORDER = {
    "bm25-uid": 0,
    "dense-uid": 1,
    "hybrid-rrf-uid": 2,
    "hybrid-reformulasi-uid": 3,
}
FIELDS = [
    "run",
    "metode",
    "dataset",
    "kelompok",
    "n",
    "hit@1",
    "hit@5",
    "mrr@5",
    "ndcg@5",
    "latensi_p50_ms",
    "latensi_p95_ms",
    "commit",
    "provider",
    "model",
    "embedding",
    "corpus_hash",
    "dataset_hash",
]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def git_optional(repo: Path, *args: str) -> str:
    try:
        return git(repo, *args)
    except subprocess.CalledProcessError:
        return ""


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def metric(row: dict[str, str], key: str) -> float | None:
    value = row.get(key, "")
    return float(value) if value else None


def fmt(value: str | float | None, digits: int = 4) -> str:
    if value in ("", None):
        return "—"
    return f"{float(value):.{digits}f}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-repo", type=Path, default=DEFAULT_EVAL)
    ap.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()

    runs = read_rows(args.eval_repo / "docs" / "ledger" / "runs.csv")
    retrieval = [
        row
        for row in runs
        if row["jenis"] == "retrieval" and row["penilaian"] == "uid"
    ]
    retrieval.sort(
        key=lambda row: (
            RUN_ORDER.get(row["run"], 99),
            row["dataset"],
            row["kelompok"],
        )
    )
    ground_truth = [row for row in runs if row["jenis"] == "ground_truth"]

    manifests: dict[str, dict] = {}
    for name in sorted({row["run"] for row in retrieval}):
        path = args.eval_repo / "results" / "retrieval" / name / "run.json"
        if path.exists():
            manifests[name] = json.loads(path.read_text(encoding="utf-8"))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "benchmark_metrics.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for row in retrieval:
            writer.writerow(
                {
                    "run": row["run"],
                    "metode": row["metode"],
                    "dataset": row["dataset"],
                    "kelompok": row["kelompok"],
                    "n": row["n"],
                    "hit@1": row["hit_at_1"],
                    "hit@5": row["hit_at_k"],
                    "mrr@5": row["mrr"],
                    "ndcg@5": row["ndcg"],
                    "latensi_p50_ms": row["latensi_p50_ms"],
                    "latensi_p95_ms": row["latensi_p95_ms"],
                    "commit": row["commit"],
                    "provider": row["provider"],
                    "model": row["model"],
                    "embedding": row["embedding"],
                    "corpus_hash": row["corpus_hash"],
                    "dataset_hash": row["dataset_hash"],
                }
            )

    results = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_repo": str(args.eval_repo),
        "source_head": git(args.eval_repo, "rev-parse", "HEAD"),
        "source_remote": git(args.eval_repo, "remote", "get-url", "origin"),
        "source_branch": git_optional(args.eval_repo, "rev-parse", "--abbrev-ref", "HEAD"),
        "source_ahead_origin_main": git_optional(
            args.eval_repo, "rev-list", "--count", "origin/main..HEAD"
        ),
        "retrieval": [
            {
                "run": row["run"],
                "metode": row["metode"],
                "dataset": row["dataset"],
                "kelompok": row["kelompok"],
                "n": int(row["n"]),
                "hit@1": metric(row, "hit_at_1"),
                "hit@5": metric(row, "hit_at_k"),
                "mrr@5": metric(row, "mrr"),
                "ndcg@5": metric(row, "ndcg"),
                "latensi_p50_ms": metric(row, "latensi_p50_ms"),
                "latensi_p95_ms": metric(row, "latensi_p95_ms"),
                "commit": row["commit"],
                "corpus_hash": row["corpus_hash"],
                "dataset_hash": row["dataset_hash"],
            }
            for row in retrieval
        ],
        "ground_truth": [
            {
                "run": row["run"],
                "metode": row["metode"],
                "dataset": row["dataset"],
                "kelompok": row["kelompok"],
                "n": int(row["n"]) if row["n"] else 0,
                "hit@1": metric(row, "hit_at_1"),
                "hit@5": metric(row, "hit_at_k"),
                "mrr@5": metric(row, "mrr"),
                "bert_f1": metric(row, "bert_f1"),
                "rouge_l": metric(row, "rouge_l_f1"),
                "ttft_p50_ms": metric(row, "ttft_p50_ms"),
                "total_p95_ms": metric(row, "total_p95_ms"),
                "commit": row["commit"],
            }
            for row in ground_truth
        ],
        "manifests": manifests,
    }
    (args.output_dir / "benchmark_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    overall = [row for row in retrieval if row["kelompok"].startswith("semua")]
    lines = [
        "# Sinkronisasi Hasil Retrieval Repo Eval",
        "",
        "## Provenance",
        "",
        f"- Repo sumber: `{args.eval_repo}`",
        f"- HEAD repo eval: `{results['source_head']}`",
        f"- Branch: `{results['source_branch']}`; ahead of `origin/main`: "
        f"{results['source_ahead_origin_main'] or '0'} commit.",
        f"- Manifest run: {', '.join(f'`{name}`' for name in manifests)}",
        "- Cakupan: agregat metrik retrieval; tanpa teks soal, jawaban, atau trace mentah.",
        "- Catatan: manifest mencatat `n_unit=269`; tabel memakai unit yang dikelompokkan "
        "(149 ir_eval + 90 complexity).",
        "",
        "## Ringkasan Retrieval (semua unit)",
        "",
        "| Metode | Dataset | n | Hit@1 | Hit@5 | MRR@5 | NDCG@5 | P50 (ms) | P95 (ms) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in overall:
        lines.append(
            f"| {row['metode']} | {row['dataset']} | {row['n']} | "
            f"{float(row['hit_at_1']):.4f} | {float(row['hit_at_k']):.4f} | "
            f"{float(row['mrr']):.4f} | {float(row['ndcg']):.4f} | "
            f"{float(row['latensi_p50_ms']):.2f} | {float(row['latensi_p95_ms']):.2f} |"
        )

    paraphrase = [
        row
        for row in retrieval
        if row["kelompok"] == "SEMANTIC_PARAPHRASE"
    ]
    if paraphrase:
        lines += [
            "",
            "## Kelompok Terlemah: SEMANTIC_PARAPHRASE",
            "",
            "| Metode | Dataset | n | Hit@1 | Hit@5 | MRR@5 |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for row in paraphrase:
            lines.append(
                f"| {row['metode']} | {row['dataset']} | {row['n']} | "
                f"{float(row['hit_at_1']):.4f} | {float(row['hit_at_k']):.4f} | "
                f"{float(row['mrr']):.4f} |"
            )

    gt_overall = [
        row for row in ground_truth if row["kelompok"].lower() == "semua"
    ]
    if gt_overall:
        lines += [
            "",
            "## Run Ground Truth Historis",
            "",
            "| Run | Model | n | Hit@1 | Hit@5 | MRR@5 | BERT F1 | ROUGE-L | TTFT P50 (ms) |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for row in gt_overall:
            lines.append(
                f"| {row['run']} | {row['model']} | {row['n']} | "
                f"{fmt(row['hit_at_1'])} | {fmt(row['hit_at_k'])} | {fmt(row['mrr'])} | "
                f"{fmt(row['bert_f1'])} | {fmt(row['rouge_l_f1'])} | "
                f"{fmt(row['ttft_p50_ms'], 1)} |"
            )

    lines += [
        "",
        "## Temuan",
        "",
        "1. Dense mengungguli BM25 pada kedua dataset; Hybrid RRF berada di antara keduanya, "
        "bukan penjumlahan kualitas.",
        "2. Query reformulation menaikkan Hit@5 ir_eval dari 0.8054 ke 0.8993, "
        "dengan biaya latensi P50 ~1.7 s.",
        "3. `SEMANTIC_PARAPHRASE` adalah kelompok terlemah untuk semua metode; "
        "ini target perbaikan berikutnya.",
        "4. Run ground truth `llama3.2:3b` bersifat historis; kualitas generasi "
        "bukan objek klaim riset.",
        "",
        "## Artefak",
        "",
        "- `benchmark_metrics.csv`: agregat per run, dataset, dan kelompok.",
        "- `benchmark_results.json`: provenance, manifest, dan agregat terstruktur.",
        "- `benchmark_summary.md`: ringkasan ini.",
        "- Skrip: `scripts/sync_eval_repo_ledger.py`.",
    ]
    (args.output_dir / "benchmark_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    readme = [
        "# Exp-035: Sinkronisasi Hasil Retrieval Repo Eval",
        "",
        "Eksperimen ini menyalin agregat retrieval dari repo eval ke buku induk repo ini. "
        "Tidak ada teks soal, jawaban, atau trace mentah yang disalin.",
        "",
        f"- Repo sumber: `{args.eval_repo}`",
        f"- HEAD: `{results['source_head']}`",
        f"- Branch: `{results['source_branch']}`; ahead of `origin/main`: "
        f"{results['source_ahead_origin_main'] or '0'} commit.",
        f"- Run: {', '.join(f'`{name}`' for name in manifests)}",
        "- Cakupan: BM25, Dense, Hybrid RRF, Hybrid + Query Reformulation; "
        "dataset ir_eval dan complexity; top_k=5.",
        "",
        "Lihat `benchmark_summary.md` untuk tabel dan temuan.",
    ]
    (args.output_dir / "README.md").write_text(
        "\n".join(readme) + "\n", encoding="utf-8"
    )
    print(f"Wrote {args.output_dir} ({len(retrieval)} retrieval rows)")


if __name__ == "__main__":
    main()
