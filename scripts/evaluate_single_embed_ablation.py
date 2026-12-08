#!/usr/bin/env python3
"""Measure the cost of sharing one embedding across consumers (Exp-048).

Compares one embedding call per query against three separate calls, which is
what Tier 2, the retrieval fallback, and the dense retriever would do without
the shared-latent design. Vectors are compared for exact equality so the
latency difference is attributed to call count, not to a different embedding.
"""

from __future__ import annotations

import csv
import json
import os
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
import sys

sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-048_single_embed_ablation"
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
CONSUMERS = 3

EmbedFn = Callable[[str], np.ndarray]


def make_embed_fn() -> EmbedFn:
    client = get_ollama_client()

    def embed(text: str) -> np.ndarray:
        response = client.embed(model=EMBED_MODEL, input=text)
        return np.asarray(response["embeddings"][0], dtype=np.float32)

    return embed


def measure(queries: list[str], embed_fn: EmbedFn, progress: bool = True) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    started = time.perf_counter()
    for index, query in enumerate(queries, start=1):
        t0 = time.perf_counter()
        shared = embed_fn(query)
        shared_ms = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        separate = [embed_fn(query) for _ in range(CONSUMERS)]
        separate_ms = (time.perf_counter() - t0) * 1000.0

        rows.append(
            {
                "query_index": index,
                "shared_ms": shared_ms,
                "separate_ms": separate_ms,
                "overhead_ms": separate_ms - shared_ms,
                "vector_equal": all(np.array_equal(shared, vector) for vector in separate),
            }
        )
        if progress:
            elapsed = time.perf_counter() - started
            eta = elapsed / index * (len(queries) - index)
            print(
                f"\r[{index}/{len(queries)}] {index / len(queries) * 100:5.1f}% "
                f"shared={shared_ms:7.1f}ms separate={separate_ms:7.1f}ms ETA={eta:5.0f}s",
                end="",
                flush=True,
            )
    if progress:
        print()
    return rows


def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def stats(key: str) -> dict[str, float]:
        values = np.asarray([row[key] for row in rows], dtype=np.float64)
        return {
            "mean": float(values.mean()),
            "p50": float(np.median(values)),
            "p95": float(np.percentile(values, 95)),
        }

    return {
        "n": len(rows),
        "consumers": CONSUMERS,
        "embed_model": EMBED_MODEL,
        "shared_ms": stats("shared_ms"),
        "separate_ms": stats("separate_ms"),
        "overhead_ms": stats("overhead_ms"),
        "all_vectors_equal": all(row["vector_equal"] for row in rows),
        "saved_calls_per_query": CONSUMERS - 1,
    }


def write_artifacts(rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(summary, indent=2) + "\n")
    with (OUT_DIR / "benchmark_metrics.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["query_index", "shared_ms", "separate_ms", "overhead_ms", "vector_equal"])
        writer.writeheader()
        writer.writerows(rows)
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    (OUT_DIR / "benchmark_summary.md").write_text(render_summary(summary))
    (OUT_DIR / "README.md").write_text(render_readme(summary))


def _fmt(stats: dict[str, float]) -> str:
    return f"{stats['mean']:.1f} / {stats['p50']:.1f} / {stats['p95']:.1f}"


def render_summary(summary: dict[str, Any]) -> str:
    equal = "identik" if summary["all_vectors_equal"] else "TIDAK identik"
    return (
        "# Ringkasan Benchmark: Ablasi Single-Embed\n\n"
        f"- Model embedding: `{summary['embed_model']}`\n"
        f"- Jumlah kueri: {summary['n']}\n"
        f"- Konsumen vektor: {summary['consumers']} (Tier 2, fallback, retriever)\n"
        f"- Vektor 1 panggilan vs 3 panggilan: {equal}\n\n"
        "| Metrik (ms) | Mean | P50 | P95 |\n"
        "|---|---|---|---|\n"
        f"| 1 panggilan (shared) | {_fmt(summary['shared_ms'])} |\n"
        f"| 3 panggilan (separate) | {_fmt(summary['separate_ms'])} |\n"
        f"| Overhead | {_fmt(summary['overhead_ms'])} |\n\n"
        "## Kesimpulan\n\n"
        f"Berbagi satu vektor menghilangkan {summary['saved_calls_per_query']} panggilan embedding per giliran. "
        "Karena vektor yang dihasilkan identik, ablasi ini mengukur biaya latensi murni dari pemisahan konsumen, "
        "bukan perbedaan kualitas routing atau retrieval.\n"
    )


def render_readme(summary: dict[str, Any]) -> str:
    return (
        "# Exp-048 - Ablasi Single-Embed Shared Latent\n\n"
        "## Hipotesis\n\n"
        "Satu panggilan embedding yang dipakai bersama oleh Tier 2, fallback retrieval, dan dense retriever "
        "lebih murah daripada memanggil embedding terpisah untuk tiap konsumen, tanpa mengubah vektor.\n\n"
        "## Setup\n\n"
        f"- {summary['n']} pertanyaan dari GT_MASTER, model `{summary['embed_model']}` via Ollama lokal.\n"
        "- Satu panggilan diukur sebagai jalur shared; tiga panggilan berurutan diukur sebagai jalur terpisah.\n"
        "- Warm-up dilakukan sebelum pengukuran; latensi memakai `time.perf_counter()`.\n\n"
        "## Artefak\n\n"
        "- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`\n\n"
        "## Batas\n\n"
        "Ini mengukur overhead I/O embedding, bukan kualitas jawaban. Centroid Tier 2 dan fallback memakai "
        "vektor yang sama persis, sehingga akurasi tidak berubah secara desain.\n"
    )


def main() -> None:
    rows = json.loads(DEFAULT_GT_PATH.read_text())
    queries = [row["question"] for row in rows]
    embed_fn = make_embed_fn()
    embed_fn(queries[0])  # warm-up
    traces = measure(queries, embed_fn)
    summary = summarise(traces)
    write_artifacts(traces, summary)
    print(json.dumps(summary, indent=2))
    print(f"wrote {OUT_DIR.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
