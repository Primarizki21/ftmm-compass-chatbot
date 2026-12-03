#!/usr/bin/env python3
"""Analisis per kategori dan paired bootstrap untuk hasil CAG vs RAG regulasi."""

import csv
import json
import random
import statistics
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TRACES = PROJECT_ROOT / "docs" / "exp-041_cag_regulation_stratified" / "benchmark_raw_traces.jsonl"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "docs" / "exp-041_cag_regulation_stratified"


def load_rows(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def category_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    result = []
    for source_type in sorted({str(row["source_type"]) for row in rows}):
        subset = [row for row in rows if str(row["source_type"]) == source_type]
        cag = [row["architectures"]["Pure CAG"] for row in subset]
        rag = [row["architectures"]["Pure RAG"] for row in subset]
        result.append({
            "source_type": source_type,
            "n": len(subset),
            "cag_fact_recall_pct": statistics.mean(x["fact_recall"] for x in cag) * 100,
            "rag_fact_recall_pct": statistics.mean(x["fact_recall"] for x in rag) * 100,
            "delta_fact_pp": (
                statistics.mean(x["fact_recall"] for x in cag)
                - statistics.mean(x["fact_recall"] for x in rag)
            ) * 100,
            "cag_semantic": statistics.mean(x["semantic_sim"] for x in cag),
            "rag_semantic": statistics.mean(x["semantic_sim"] for x in rag),
            "cag_p50_latency_ms": statistics.median(x["total_latency_ms"] for x in cag),
            "rag_p50_latency_ms": statistics.median(x["total_latency_ms"] for x in rag),
        })
    return result


def paired_bootstrap(
    rows: list[dict[str, Any]],
    metric: str,
    iterations: int = 10000,
    seed: int = 42,
) -> dict[str, float]:
    rng = random.Random(seed)
    deltas = [
        row["architectures"]["Pure CAG"][metric]
        - row["architectures"]["Pure RAG"][metric]
        for row in rows
    ]
    means = []
    for _ in range(iterations):
        sample = [deltas[rng.randrange(len(deltas))] for _ in deltas]
        means.append(statistics.mean(sample))
    means.sort()
    return {
        "mean_delta": statistics.mean(deltas),
        "ci95_low": means[int(0.025 * iterations)],
        "ci95_high": means[int(0.975 * iterations) - 1],
        "cag_wins": sum(1 for d in deltas if d > 0),
        "rag_wins": sum(1 for d in deltas if d < 0),
        "ties": sum(1 for d in deltas if d == 0),
    }


def routing_failures(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    failures = []
    for row in rows:
        reasons = []
        if row.get("tier2_blocked"):
            reasons.append("tier2_false_refusal")
        if row.get("decider_route") != "REGULATION_SOP":
            reasons.append("route_mismatch")
        if reasons:
            failures.append({
                "id": row["id"],
                "source_type": row["source_type"],
                "question": row["question"],
                "decider_route": row["decider_route"],
                "tier2_blocked": row["tier2_blocked"],
                "reasons": reasons,
            })
    return failures


def cache_zero_hits(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    misses = []
    for index, row in enumerate(rows, start=1):
        usage = row["architectures"]["Pure CAG"]["usage"]
        if usage["cache_hit_tokens"] == 0:
            misses.append({
                "index": index,
                "id": row["id"],
                "prompt_tokens": usage["prompt_tokens"],
                "question": row["question"],
            })
    return misses


def main() -> None:
    traces = DEFAULT_TRACES
    output_dir = DEFAULT_OUTPUT_DIR
    rows = load_rows(traces)
    categories = category_rows(rows)

    with open(output_dir / "benchmark_by_category.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(categories[0].keys()))
        writer.writeheader()
        for row in categories:
            writer.writerow({
                key: round(value, 4) if isinstance(value, float) else value
                for key, value in row.items()
            })

    paired = {
        "fact_recall": paired_bootstrap(rows, "fact_recall"),
        "semantic_sim": paired_bootstrap(rows, "semantic_sim"),
    }
    stats = {
        "queries": len(rows),
        "paired": paired,
        "routing_failures": routing_failures(rows),
        "cache_zero_hits": cache_zero_hits(rows),
    }
    (output_dir / "benchmark_paired_stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Analisis per Kategori: CAG vs RAG Regulasi\n",
        "| Kategori | n | CAG Fact | RAG Fact | Delta | CAG Semantic | RAG Semantic | CAG P50 | RAG P50 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in categories:
        lines.append(
            f"| {row['source_type']} | {row['n']} | "
            f"{row['cag_fact_recall_pct']:.2f}% | {row['rag_fact_recall_pct']:.2f}% | "
            f"{row['delta_fact_pp']:+.2f} pp | {row['cag_semantic']:.4f} | "
            f"{row['rag_semantic']:.4f} | {row['cag_p50_latency_ms']:.1f} ms | "
            f"{row['rag_p50_latency_ms']:.1f} ms |"
        )
    fact = paired["fact_recall"]
    semantic = paired["semantic_sim"]
    lines.extend([
        "\n## Paired Bootstrap (10.000 resample)\n",
        f"- Fact recall delta: **{fact['mean_delta']*100:+.2f} pp** "
        f"(95% CI {fact['ci95_low']*100:+.2f} .. {fact['ci95_high']*100:+.2f}); "
        f"CAG menang {fact['cag_wins']}, RAG menang {fact['rag_wins']}, tie {fact['ties']}.",
        f"- Semantic delta: **{semantic['mean_delta']:+.4f}** "
        f"(95% CI {semantic['ci95_low']:+.4f} .. {semantic['ci95_high']:+.4f}); "
        f"CAG menang {semantic['cag_wins']}, RAG menang {semantic['rag_wins']}, tie {semantic['ties']}.",
        "\n## Routing / FRR Failures\n",
        f"- Total failure: {len(stats['routing_failures'])}/80.",
    ])
    for failure in stats["routing_failures"]:
        lines.append(
            f"- `{failure['id']}` ({failure['source_type']}): {', '.join(failure['reasons'])}; "
            f"route=`{failure['decider_route']}`; {failure['question'][:120]}"
        )
    lines.extend([
        "\n## Cache Zero-Hit\n",
        f"- Query CAG tanpa cache hit: {len(stats['cache_zero_hits'])}/80.",
        "- Query pertama adalah cold start; zero-hit berikutnya menunjukkan eviction/TTL atau jeda retry.",
    ])
    (output_dir / "benchmark_by_category.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
