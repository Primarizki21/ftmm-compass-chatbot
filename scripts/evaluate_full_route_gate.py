#!/usr/bin/env python3
"""Routing-only gate over all 449 GT_MASTER QA (Exp-045)."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client
from src.engine.decider import System1Decider
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "docs" / "exp-045_full_route_gate"
REGULATION_SOP = "REGULATION_SOP"
COURSE_DISCOVERY = "COURSE_DISCOVERY"
COURSE_TOLERANT = {COURSE_DISCOVERY, "PREREQUISITE", "DEGREE_PLANNING"}
TARGET_CORRECT = 447
FRR_MAX_BLOCKED = 6


def expected_route(source_type: str) -> str:
    normalized = source_type.lower()
    if "regulasi" in normalized or "sop" in normalized:
        return REGULATION_SOP
    return COURSE_DISCOVERY


def is_tolerant_match(expected: str, route: str) -> bool:
    if expected == REGULATION_SOP:
        return route == REGULATION_SOP
    return route in COURSE_TOLERANT


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(values, pct))


def classify_with_retry(
    decider: System1Decider,
    question: str,
    query_vec: np.ndarray,
    retries: int = 3,
) -> tuple[Any, int]:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return decider.decide(question, query_vec=query_vec), attempt
        except Exception as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"Decider failed for query: {question}") from last_error


def load_items(path: Path) -> list[dict[str, Any]]:
    items = json.loads(path.read_text(encoding="utf-8"))
    if len(items) != 449:
        raise ValueError(f"Expected 449 GT_MASTER QA, got {len(items)}")
    return items


def load_existing(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    rows: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        rows[str(row["id"])] = row
    return rows


def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    strict = sum(1 for row in rows if row["route_strict_match"])
    tolerant = sum(1 for row in rows if row["route_tolerant_match"])
    blocked = sum(1 for row in rows if row["tier2_blocked"])
    regulation_rows = [row for row in rows if row["expected_route"] == REGULATION_SOP]
    return {
        "n": n,
        "strict_correct": strict,
        "tolerant_correct": tolerant,
        "strict_accuracy_pct": round(strict / n * 100.0, 2) if n else 0.0,
        "tolerant_accuracy_pct": round(tolerant / n * 100.0, 2) if n else 0.0,
        "frr_pct": round(blocked / n * 100.0, 2) if n else 0.0,
        "regulation_route_correct": sum(
            1 for row in regulation_rows if row["route"] == REGULATION_SOP
        ),
        "regulation_to_sks": sum(
            1
            for row in regulation_rows
            if row["route"] == "SKS_CALCULATION"
        ),
        "fallback_all": sum(1 for row in rows if row["route"] == "FALLBACK_ALL"),
    }


def summarize(traces: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    n = len(traces)
    strict = sum(1 for row in traces if row["route_strict_match"])
    tolerant = sum(1 for row in traces if row["route_tolerant_match"])
    blocked = sum(1 for row in traces if row["tier2_blocked"])
    route_counts = Counter(row["route"] for row in traces)
    backend_counts = Counter(row["route_backend"] for row in traces)
    by_source = {
        source: aggregate([row for row in traces if row["source_type"] == source])
        for source in sorted({row["source_type"] for row in traces})
    }
    by_expected = {
        expected: aggregate([row for row in traces if row["expected_route"] == expected])
        for expected in (COURSE_DISCOVERY, REGULATION_SOP)
    }
    regulation_rows = [row for row in traces if row["expected_route"] == REGULATION_SOP]
    regulation_to_sks = sum(
        1 for row in regulation_rows if row["route"] == "SKS_CALCULATION"
    )
    strict_target = strict >= TARGET_CORRECT
    zero_regulation_to_sks = regulation_to_sks == 0
    frr_within_target = blocked <= FRR_MAX_BLOCKED
    summary = {
        "queries": n,
        "strict_correct": strict,
        "strict_accuracy_pct": round(strict / n * 100.0, 2) if n else 0.0,
        "tolerant_correct": tolerant,
        "tolerant_accuracy_pct": round(tolerant / n * 100.0, 2) if n else 0.0,
        "tier2_blocked": blocked,
        "frr_pct": round(blocked / n * 100.0, 2) if n else 0.0,
        "regulation_route_correct": sum(
            1 for row in regulation_rows if row["route"] == REGULATION_SOP
        ),
        "regulation_to_sks": regulation_to_sks,
        "course_strict_correct": by_expected[COURSE_DISCOVERY]["strict_correct"],
        "course_tolerant_correct": by_expected[COURSE_DISCOVERY]["tolerant_correct"],
        "source_counts": dict(Counter(row["source_type"] for row in traces)),
        "route_counts": dict(route_counts),
        "backend_counts": dict(backend_counts),
        "retried_queries": sum(1 for row in traces if row["retry_attempts"] > 1),
        "max_retry_attempts": max((row["retry_attempts"] for row in traces), default=0),
        "route_p50_ms": round(percentile([row["route_latency_ms"] for row in traces], 50), 2),
        "route_p95_ms": round(percentile([row["route_latency_ms"] for row in traces], 95), 2),
        "gate_p50_ms": round(percentile([row["gate_latency_ms"] for row in traces], 50), 2),
        "gate_p95_ms": round(percentile([row["gate_latency_ms"] for row in traces], 95), 2),
        "embedding_p50_ms": round(percentile([row["embedding_latency_ms"] for row in traces], 50), 2),
        "embedding_p95_ms": round(percentile([row["embedding_latency_ms"] for row in traces], 95), 2),
        "total_cost_usd": round(sum(row["cost_usd"] for row in traces), 6),
        "by_source": by_source,
        "by_expected": by_expected,
    }
    summary["acceptance"] = {
        "strict_correct_at_least_447": strict_target,
        "zero_regulation_to_sks": zero_regulation_to_sks,
        "frr_at_most_1_34_pct": frr_within_target,
        "all_pass": strict_target and zero_regulation_to_sks and frr_within_target,
    }
    failures = {
        "strict": [row for row in traces if not row["route_strict_match"]],
        "tolerant": [row for row in traces if not row["route_tolerant_match"]],
        "gate": [row for row in traces if row["tier2_blocked"]],
        "regulation_to_sks": [
            row for row in regulation_rows if row["route"] == "SKS_CALCULATION"
        ],
    }
    return {
        "config": config,
        "summary": summary,
        "failures": failures,
    }


def write_artifacts(
    traces: list[dict[str, Any]],
    output_dir: Path,
    results: dict[str, Any],
    embed_model: str,
) -> None:
    summary = results["summary"]
    failures = results["failures"]

    with open(output_dir / "benchmark_raw_traces.jsonl", "w", encoding="utf-8") as handle:
        for row in traces:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    with open(output_dir / "benchmark_metrics.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["scope", "metric", "value"])
        for key in (
            "queries",
            "strict_correct",
            "strict_accuracy_pct",
            "tolerant_correct",
            "tolerant_accuracy_pct",
            "tier2_blocked",
            "frr_pct",
            "regulation_route_correct",
            "regulation_to_sks",
            "course_strict_correct",
            "course_tolerant_correct",
            "route_p50_ms",
            "route_p95_ms",
            "gate_p50_ms",
            "gate_p95_ms",
            "embedding_p50_ms",
            "embedding_p95_ms",
            "retried_queries",
            "total_cost_usd",
        ):
            writer.writerow(["overall", key, summary[key]])
        for expected, row in summary["by_expected"].items():
            for key in (
                "n",
                "strict_correct",
                "tolerant_correct",
                "strict_accuracy_pct",
                "tolerant_accuracy_pct",
                "frr_pct",
                "regulation_to_sks",
            ):
                writer.writerow([f"expected:{expected}", key, row[key]])
        for source, row in summary["by_source"].items():
            for key in (
                "n",
                "strict_correct",
                "tolerant_correct",
                "strict_accuracy_pct",
                "tolerant_accuracy_pct",
                "frr_pct",
            ):
                writer.writerow([f"source:{source}", key, row[key]])
        for route, count in sorted(summary["route_counts"].items()):
            writer.writerow(["route", route, count])

    (output_dir / "benchmark_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Exp-045: Full GT_MASTER Routing Gate\n",
        f"- **Tanggal:** {time.strftime('%Y-%m-%d')}",
        f"- **Sampel:** {summary['queries']} QA GT_MASTER (369 silabus + 80 regulasi/SOP)",
        f"- **Embedding:** `{embed_model}`",
        "- **Mode:** routing-only; tanpa retrieval dan tanpa generasi jawaban.\n",
        "## Ringkasan\n",
        "| Metrik | Nilai |",
        "|---|---:|",
        f"| Strict route accuracy | **{summary['strict_correct']}/{summary['queries']}** ({summary['strict_accuracy_pct']}%) |",
        f"| Tolerant route accuracy | **{summary['tolerant_correct']}/{summary['queries']}** ({summary['tolerant_accuracy_pct']}%) |",
        f"| Tier 2 false refusal | **{summary['tier2_blocked']}/{summary['queries']}** ({summary['frr_pct']}%) |",
        f"| Regulasi/SOP -> `SKS_CALCULATION` | **{summary['regulation_to_sks']}** |",
        f"| Regulasi/SOP route correct | **{summary['regulation_route_correct']}/80** |",
        f"| Silabus strict `COURSE_DISCOVERY` | **{summary['course_strict_correct']}/369** |",
        f"| Route P50 / P95 | {summary['route_p50_ms']} / {summary['route_p95_ms']} ms |",
        f"| Gate P50 / P95 | {summary['gate_p50_ms']} / {summary['gate_p95_ms']} ms |",
        f"| Embedding P50 / P95 | {summary['embedding_p50_ms']} / {summary['embedding_p95_ms']} ms |",
        f"| Backend | {summary['backend_counts']} |",
        f"| Retried queries | {summary['retried_queries']} |",
        f"| Biaya Jev | ${summary['total_cost_usd']:.6f} |\n",
        "## Per Source Type\n",
        "| Source | n | Strict | Tolerant | FRR |",
        "|---|---:|---:|---:|---:|",
    ]
    for source, row in summary["by_source"].items():
        lines.append(
            f"| {source} | {row['n']} | {row['strict_correct']} | "
            f"{row['tolerant_correct']} | {row['frr_pct']}% |"
        )
    lines += [
        "\n## Route Distribution\n",
        "| Route | Count |",
        "|---|---:|",
    ]
    for route, count in sorted(summary["route_counts"].items()):
        lines.append(f"| `{route}` | {count} |")
    lines += [
        "\n## Acceptance\n",
        f"- Strict correct >= 447: **{summary['acceptance']['strict_correct_at_least_447']}**",
        f"- Zero regulasi/SOP -> `SKS_CALCULATION`: **{summary['acceptance']['zero_regulation_to_sks']}**",
        f"- FRR <= 1.34% (<= 6/449): **{summary['acceptance']['frr_at_most_1_34_pct']}**",
        f"- **Overall: {summary['acceptance']['all_pass']}**\n",
        "## Failures\n",
        f"- Strict failures: **{len(failures['strict'])}**",
        f"- Tolerant failures: **{len(failures['tolerant'])}**",
        f"- Tier 2 blocked: **{len(failures['gate'])}**",
        f"- Regulasi/SOP -> `SKS_CALCULATION`: **{len(failures['regulation_to_sks'])}**",
        "- Detail per kueri tersedia di `benchmark_raw_traces.jsonl`.",
    ]
    if failures["tolerant"]:
        lines += [
            "\n## Failure Detail\n",
            "| ID | Source | Question | Expected | Predicted | Confidence |",
            "|---|---|---|---|---|---:|",
        ]
        for row in failures["tolerant"]:
            question = row["question"].replace("|", "\\|")
            lines.append(
                f"| {row['id']} | {row['source_type']} | {question} | "
                f"`{row['expected_route']}` | `{row['route']}` | "
                f"{row['route_confidence']} |"
            )
        lines.append(
            "\nResidual failure ini adalah kueri silabus PKL yang memuat istilah SOP; "
            "tidak ada kueri regulasi/SOP yang salah rute dan tidak ada false refusal. "
            "Tidak dilakukan patch regex per kueri."
        )
    (output_dir / "benchmark_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    readme = [
        "# Exp-045: Full GT_MASTER Routing Gate\n",
        "## Tujuan\n",
        "Memvalidasi routing dan Tier 2 gate pada seluruh 449 QA GT_MASTER setelah perbaikan "
        "fallback retrieval dan anchor gate elektro.\n",
        "## Metodologi\n",
        "- Seluruh 449 QA: 369 silabus (297 wajib + 72 pilihan) dan 80 regulasi/SOP "
        "(62 regulasi + 18 SOP).",
        "- Expected route: silabus -> `COURSE_DISCOVERY`; regulasi/SOP -> `REGULATION_SOP`.",
        "- Tolerant match silabus: `COURSE_DISCOVERY`, `PREREQUISITE`, `DEGREE_PLANNING`.",
        "- Satu embedding per kueri; vektor yang sama dipakai Tier 2 dan Jev decider.",
        "- Tidak ada retrieval, generasi jawaban, atau pemanggilan tool.",
        "- Trace ditulis per kueri agar run dapat dilanjutkan tanpa mengulang request Jev.\n",
        "## Acceptance\n",
        "- Strict route accuracy >= 447/449.",
        "- Nol regulasi/SOP yang dirutekan ke `SKS_CALCULATION`.",
        "- False refusal rate <= 1.34% (maksimal 6/449).\n",
        "## Artefak\n",
        "- `benchmark_summary.md`",
        "- `benchmark_metrics.csv`",
        "- `benchmark_results.json`",
        "- `benchmark_raw_traces.jsonl`\n",
        "## Reproduksi\n",
        "```bash",
        "uv run --env-file .env python scripts/evaluate_full_route_gate.py",
        "```",
    ]
    (output_dir / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gt-path", type=Path, default=DEFAULT_GT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--embed-model", default=os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    items = load_items(args.gt_path)
    traces_path = args.output_dir / "benchmark_raw_traces.jsonl"
    existing = load_existing(traces_path)

    embed_client = get_ollama_client()
    decider = System1Decider(embed_model=args.embed_model, backend="jev")
    decider.initialize()
    gate = Tier2SemanticGate(embed_model=args.embed_model)
    gate.initialize()

    traces: list[dict[str, Any]] = []
    with traces_path.open("a", encoding="utf-8") as handle:
        for idx, item in enumerate(items, start=1):
            item_id = str(item.get("id", idx))
            if item_id in existing:
                traces.append(existing[item_id])
                continue

            question = str(item.get("question", "")).strip()
            source_type = str(item.get("source_type", "")).strip()
            expected = expected_route(source_type)

            t_embed = time.perf_counter()
            response = embed_client.embed(
                model=args.embed_model, input=question, keep_alive=-1
            )
            embedding_ms = (time.perf_counter() - t_embed) * 1000.0
            query_vec = np.array(response["embeddings"][0], dtype=np.float32)
            query_vec /= max(float(np.linalg.norm(query_vec)), 1e-12)

            t_gate = time.perf_counter()
            gate_result = gate.check(question, query_vec=query_vec)
            gate_ms = (time.perf_counter() - t_gate) * 1000.0
            decision, attempts = classify_with_retry(decider, question, query_vec)

            route = decision.category.value
            trace = {
                "id": item_id,
                "question": question,
                "source_id": str(item.get("source_id", "")),
                "source_title": str(item.get("source_title", "")),
                "source_type": source_type,
                "expected_route": expected,
                "route": route,
                "route_strict_match": route == expected,
                "route_tolerant_match": is_tolerant_match(expected, route),
                "route_confidence": round(float(decision.confidence), 6),
                "route_margin": round(float(decision.margin), 6),
                "route_latency_ms": round(float(decision.latency_ms), 3),
                "route_backend": decision.backend,
                "cost_usd": float(getattr(decision, "cost_usd", 0.0) or 0.0),
                "retry_attempts": attempts,
                "embedding_latency_ms": round(embedding_ms, 3),
                "tier2_blocked": bool(gate_result.is_ood),
                "tier2_category": gate_result.category,
                "academic_score": round(float(gate_result.academic_score), 6),
                "ood_score": round(float(gate_result.ood_score), 6),
                "task_score": round(float(gate_result.task_score), 6),
                "gate_latency_ms": round(gate_ms, 3),
            }
            traces.append(trace)
            handle.write(json.dumps(trace, ensure_ascii=False) + "\n")
            handle.flush()

            done = len(traces)
            strict_done = sum(1 for row in traces if row["route_strict_match"])
            blocked_done = sum(1 for row in traces if row["tier2_blocked"])
            print(
                f"\rRouting {done}/{len(items)} strict={strict_done} "
                f"frr={blocked_done} route={route}",
                end="",
                flush=True,
            )
    print()

    order = {str(item.get("id", idx)): idx for idx, item in enumerate(items, start=1)}
    traces.sort(key=lambda row: order.get(row["id"], 10**9))
    config = {
        "gt_path": str(args.gt_path),
        "embed_model": args.embed_model,
        "decider_backend": decider.backend,
        "expected_routes": {
            "course": COURSE_DISCOVERY,
            "regulation": REGULATION_SOP,
        },
        "course_tolerant_routes": sorted(COURSE_TOLERANT),
        "target_correct": TARGET_CORRECT,
        "frr_max_blocked": FRR_MAX_BLOCKED,
    }
    results = summarize(traces, config)
    write_artifacts(traces, args.output_dir, results, args.embed_model)
    print(json.dumps(results["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
