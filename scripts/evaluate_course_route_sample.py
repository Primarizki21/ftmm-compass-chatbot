#!/usr/bin/env python3
"""Build and evaluate a stratified course-syllabus routing sample."""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_ollama_client
from src.engine.decider import System1Decider
from src.guardrails.tier2_semantic_gate import Tier2SemanticGate

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
DEFAULT_CATALOG_PATH = PROJECT_ROOT / "data" / "courses_catalog.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "docs" / "exp-044_course_route_sample"
COURSE_SOURCE_TYPES = ("Silabus Wajib", "Silabus Pilihan")
EXPECTED_ROUTE = "COURSE_DISCOVERY"
TOLERANT_ROUTES = {"COURSE_DISCOVERY", "PREREQUISITE", "DEGREE_PLANNING"}
DEFAULT_SEED = 20261204
DEFAULT_PER_PRODI = 20
DEFAULT_PILIHAN_PER_PRODI = 5


def _id_key(item: dict[str, Any]) -> tuple[int, str]:
    value = str(item.get("id", ""))
    return (int(value), value) if value.isdigit() else (10**9, value)


def resolve_prodi(
    item: dict[str, Any],
    catalog_by_code: dict[str, list[dict[str, Any]]],
    prodis: list[str],
) -> tuple[str | None, str]:
    question = str(item.get("question", "")).lower()
    explicit = [prodi for prodi in prodis if prodi.lower() in question]
    if len(explicit) == 1:
        return explicit[0], "question"
    matches = catalog_by_code.get(str(item.get("source_id", "")), [])
    if len(matches) == 1:
        return str(matches[0]["program_studi"]), "unique_code"
    return None, "ambiguous"


def build_course_sample(
    gt_items: list[dict[str, Any]],
    catalog: list[dict[str, Any]],
    seed: int = DEFAULT_SEED,
    per_prodi: int = DEFAULT_PER_PRODI,
    pilihan_per_prodi: int = DEFAULT_PILIHAN_PER_PRODI,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    prodis = sorted({str(course["program_studi"]) for course in catalog})
    catalog_by_code: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for course in catalog:
        catalog_by_code[str(course["kode_mk"])].append(course)

    eligible: list[dict[str, Any]] = []
    excluded = Counter()
    for item in gt_items:
        if item.get("source_type") not in COURSE_SOURCE_TYPES:
            continue
        prodi, basis = resolve_prodi(item, catalog_by_code, prodis)
        if prodi is None:
            excluded["ambiguous_prodi"] += 1
            continue
        matches = [
            course
            for course in catalog_by_code.get(str(item.get("source_id", "")), [])
            if str(course["program_studi"]) == prodi
        ]
        if len(matches) != 1:
            excluded["catalog_match_not_unique"] += 1
            continue
        course = matches[0]
        eligible.append(
            {
                "id": str(item["id"]),
                "question": str(item["question"]),
                "source_type": str(item["source_type"]),
                "source_id": str(item["source_id"]),
                "source_title": str(item.get("source_title", "")),
                "prodi": prodi,
                "mapping_basis": basis,
                "semester": int(course["semester"]),
                "sks": int(course["sks"]),
            }
        )

    by_group: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for item in eligible:
        by_group[(item["prodi"], item["source_type"])].append(item)
    for rows in by_group.values():
        rows.sort(key=_id_key)

    rng = random.Random(seed)
    sample: list[dict[str, Any]] = []
    allocation: dict[str, dict[str, int]] = {}
    for prodi in prodis:
        pilihan_pool = by_group.get((prodi, "Silabus Pilihan"), [])
        pilihan_n = min(pilihan_per_prodi, len(pilihan_pool))
        wajib_pool = by_group.get((prodi, "Silabus Wajib"), [])
        wajib_n = per_prodi - pilihan_n
        if len(wajib_pool) < wajib_n:
            raise ValueError(f"{prodi}: need {wajib_n} wajib rows, have {len(wajib_pool)}")
        selected = rng.sample(wajib_pool, wajib_n) + rng.sample(pilihan_pool, pilihan_n)
        sample.extend(selected)
        allocation[prodi] = {
            "wajib": wajib_n,
            "pilihan": pilihan_n,
            "eligible_wajib": len(wajib_pool),
            "eligible_pilihan": len(pilihan_pool),
        }

    sample.sort(key=_id_key)
    ids = [item["id"] for item in sample]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate QA ids in course sample")
    if len(sample) != per_prodi * len(prodis):
        raise ValueError(f"Expected {per_prodi * len(prodis)} rows, got {len(sample)}")

    metadata = {
        "seed": seed,
        "per_prodi": per_prodi,
        "pilihan_per_prodi": pilihan_per_prodi,
        "prodis": prodis,
        "sample_size": len(sample),
        "source_counts": dict(Counter(item["source_type"] for item in sample)),
        "prodi_counts": dict(Counter(item["prodi"] for item in sample)),
        "allocation": allocation,
        "eligible_counts": dict(Counter(item["source_type"] for item in eligible)),
        "excluded": dict(excluded),
        "mapping_basis_counts": dict(Counter(item["mapping_basis"] for item in sample)),
    }
    return sample, metadata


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


def evaluate_sample(
    items: list[dict[str, Any]],
    output_dir: Path,
    embed_model: str,
    sample_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "sample_ids.json").write_text(
        json.dumps(
            {**(sample_metadata or {}), "items": items},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    embed_client = get_ollama_client()
    decider = System1Decider(embed_model=embed_model)
    decider.initialize()
    gate = Tier2SemanticGate(embed_model=embed_model)
    gate.initialize()

    traces: list[dict[str, Any]] = []
    route_latencies: list[float] = []
    gate_latencies: list[float] = []
    retry_counts: list[int] = []

    for idx, item in enumerate(items, start=1):
        question = item["question"]
        response = embed_client.embed(model=embed_model, input=question, keep_alive=-1)
        query_vec = np.array(response["embeddings"][0], dtype=np.float32)
        query_vec /= max(float(np.linalg.norm(query_vec)), 1e-12)

        t0 = time.perf_counter()
        gate_result = gate.check(question, query_vec=query_vec)
        gate_ms = (time.perf_counter() - t0) * 1000.0
        decision, attempts = classify_with_retry(decider, question, query_vec)
        route_latencies.append(decision.latency_ms)
        gate_latencies.append(gate_ms)
        retry_counts.append(attempts)

        route = decision.category.value
        traces.append(
            {
                **{key: item[key] for key in (
                    "id",
                    "question",
                    "source_type",
                    "source_id",
                    "source_title",
                    "prodi",
                    "mapping_basis",
                    "semester",
                    "sks",
                )},
                "expected_route": EXPECTED_ROUTE,
                "route": route,
                "route_strict_match": route == EXPECTED_ROUTE,
                "route_tolerant_match": route in TOLERANT_ROUTES,
                "route_confidence": round(float(decision.confidence), 6),
                "route_margin": round(float(decision.margin), 6),
                "route_latency_ms": round(float(decision.latency_ms), 3),
                "route_backend": decision.backend,
                "retry_attempts": attempts,
                "tier2_blocked": bool(gate_result.is_ood),
                "tier2_category": gate_result.category,
                "academic_score": round(float(gate_result.academic_score), 6),
                "ood_score": round(float(gate_result.ood_score), 6),
                "task_score": round(float(gate_result.task_score), 6),
                "gate_latency_ms": round(gate_ms, 3),
            }
        )
        print(f"\rRouting {idx}/{len(items)}", end="", flush=True)
    print()

    def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
        n = len(rows)
        strict = sum(row["route_strict_match"] for row in rows)
        tolerant = sum(row["route_tolerant_match"] for row in rows)
        blocked = sum(row["tier2_blocked"] for row in rows)
        return {
            "n": n,
            "strict_correct": strict,
            "tolerant_correct": tolerant,
            "strict_accuracy_pct": round(strict / n * 100.0, 2),
            "tolerant_accuracy_pct": round(tolerant / n * 100.0, 2),
            "frr_pct": round(blocked / n * 100.0, 2),
        }

    by_prodi = {
        prodi: aggregate([row for row in traces if row["prodi"] == prodi])
        for prodi in sorted({row["prodi"] for row in traces})
    }
    by_source = {
        source: aggregate([row for row in traces if row["source_type"] == source])
        for source in COURSE_SOURCE_TYPES
    }
    route_counts = Counter(row["route"] for row in traces)
    summary = {
        "queries": len(traces),
        **aggregate(traces),
        "source_counts": dict(Counter(row["source_type"] for row in traces)),
        "prodi_counts": dict(Counter(row["prodi"] for row in traces)),
        "route_counts": dict(route_counts),
        "sks_calculation_count": route_counts.get("SKS_CALCULATION", 0),
        "regulation_sop_count": route_counts.get("REGULATION_SOP", 0),
        "fallback_all_count": route_counts.get("FALLBACK_ALL", 0),
        "backend_counts": dict(Counter(row["route_backend"] for row in traces)),
        "retried_queries": sum(1 for attempts in retry_counts if attempts > 1),
        "max_retry_attempts": max(retry_counts),
        "route_p50_ms": round(percentile(route_latencies, 50), 2),
        "route_p95_ms": round(percentile(route_latencies, 95), 2),
        "gate_p50_ms": round(percentile(gate_latencies, 50), 2),
        "gate_p95_ms": round(percentile(gate_latencies, 95), 2),
        "by_prodi": by_prodi,
        "by_source": by_source,
    }
    summary["acceptance"] = {
        "tolerant_accuracy_ge_99": summary["tolerant_correct"] >= 99,
        "zero_sks_calculation": summary["sks_calculation_count"] == 0,
        "zero_regulation_sop": summary["regulation_sop_count"] == 0,
        "zero_false_refusal": summary["frr_pct"] == 0.0,
        "fallback_all_le_1": summary["fallback_all_count"] <= 1,
        "all_pass": (
            summary["tolerant_correct"] >= 99
            and summary["sks_calculation_count"] == 0
            and summary["regulation_sop_count"] == 0
            and summary["frr_pct"] == 0.0
            and summary["fallback_all_count"] <= 1
        ),
    }

    failures = {
        "strict": [row for row in traces if not row["route_strict_match"]],
        "tolerant": [row for row in traces if not row["route_tolerant_match"]],
        "gate": [row for row in traces if row["tier2_blocked"]],
    }
    with open(output_dir / "benchmark_raw_traces.jsonl", "w", encoding="utf-8") as f:
        for row in traces:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    with open(output_dir / "benchmark_metrics.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["scope", "metric", "value"])
        for key in (
            "queries",
            "strict_correct",
            "strict_accuracy_pct",
            "tolerant_correct",
            "tolerant_accuracy_pct",
            "frr_pct",
            "route_p50_ms",
            "route_p95_ms",
            "gate_p50_ms",
            "gate_p95_ms",
            "sks_calculation_count",
            "regulation_sop_count",
            "fallback_all_count",
            "retried_queries",
        ):
            writer.writerow(["overall", key, summary[key]])
        for prodi, row in by_prodi.items():
            for key in ("n", "strict_correct", "tolerant_correct", "tolerant_accuracy_pct", "frr_pct"):
                writer.writerow([f"prodi:{prodi}", key, row[key]])
        for source, row in by_source.items():
            for key in ("n", "strict_correct", "tolerant_correct", "tolerant_accuracy_pct", "frr_pct"):
                writer.writerow([f"source:{source}", key, row[key]])
        for route, count in sorted(route_counts.items()):
            writer.writerow(["route", route, count])

    results = {
        "config": {
            "gt_path": str(DEFAULT_GT_PATH),
            "catalog_path": str(DEFAULT_CATALOG_PATH),
            "embed_model": embed_model,
            "decider_backend": decider.backend,
            "expected_route": EXPECTED_ROUTE,
            "tolerant_routes": sorted(TOLERANT_ROUTES),
        },
        "summary": summary,
        "failures": failures,
    }
    (output_dir / "benchmark_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    source_label = " + ".join(
        f"{count} {source}" for source, count in sorted(summary["source_counts"].items())
    )
    summary_lines = [
        "# Course Route Sample: Silabus Wajib/Pilihan\n",
        f"- **Tanggal:** {time.strftime('%Y-%m-%d')}",
        f"- **Dataset:** {summary['queries']} QA ({source_label})",
        f"- **Embedding:** `{embed_model}`",
        f"- **Decision backend:** `{decider.backend}`",
        f"- **Expected route:** `{EXPECTED_ROUTE}` (tolerant: {', '.join(sorted(TOLERANT_ROUTES))})\n",
        "## Hasil",
        "| Metrik | Nilai |",
        "|---|---:|",
        f"| Tolerant route accuracy | **{summary['tolerant_accuracy_pct']:.2f}%** "
        f"({summary['tolerant_correct']}/{summary['queries']}) |",
        f"| Strict `COURSE_DISCOVERY` | {summary['strict_accuracy_pct']:.2f}% "
        f"({summary['strict_correct']}/{summary['queries']}) |",
        f"| Tier 2 FRR | **{summary['frr_pct']:.2f}%** |",
        f"| `SKS_CALCULATION` | **{summary['sks_calculation_count']}** |",
        f"| `REGULATION_SOP` | **{summary['regulation_sop_count']}** |",
        f"| `FALLBACK_ALL` | **{summary['fallback_all_count']}** |",
        f"| Route P50 / P95 | {summary['route_p50_ms']:.2f} / {summary['route_p95_ms']:.2f} ms |",
        f"| Gate P50 / P95 | {summary['gate_p50_ms']:.2f} / {summary['gate_p95_ms']:.2f} ms |",
        f"| Backend | {summary['backend_counts']} |",
        f"| Retried queries | {summary['retried_queries']} |",
        "\n## Per Prodi",
        "| Prodi | n | Tolerant | Strict | FRR |",
        "|---|---:|---:|---:|---:|",
    ]
    for prodi, row in by_prodi.items():
        summary_lines.append(
            f"| {prodi} | {row['n']} | {row['tolerant_correct']}/{row['n']} "
            f"({row['tolerant_accuracy_pct']:.2f}%) | {row['strict_correct']}/{row['n']} "
            f"| {row['frr_pct']:.2f}% |"
        )
    summary_lines += [
        "\n## Per Source",
        "| Source | n | Tolerant | Strict | FRR |",
        "|---|---:|---:|---:|---:|",
    ]
    for source, row in by_source.items():
        summary_lines.append(
            f"| {source} | {row['n']} | {row['tolerant_correct']}/{row['n']} "
            f"({row['tolerant_accuracy_pct']:.2f}%) | {row['strict_correct']}/{row['n']} "
            f"| {row['frr_pct']:.2f}% |"
        )
    summary_lines += [
        "\n## Route Distribution",
        "| Route | Count |",
        "|---|---:|",
    ]
    for route, count in sorted(route_counts.items()):
        summary_lines.append(f"| `{route}` | {count} |")
    summary_lines += [
        "\n## Acceptance",
        f"- Tolerant accuracy >= 99%: **{summary['acceptance']['tolerant_accuracy_ge_99']}**",
        f"- Zero `SKS_CALCULATION`: **{summary['acceptance']['zero_sks_calculation']}**",
        f"- Zero `REGULATION_SOP`: **{summary['acceptance']['zero_regulation_sop']}**",
        f"- Zero false refusal: **{summary['acceptance']['zero_false_refusal']}**",
        f"- `FALLBACK_ALL` <= 1: **{summary['acceptance']['fallback_all_le_1']}**",
        f"- **Overall: {summary['acceptance']['all_pass']}**",
        "\n## Failures",
        f"- Strict failures: **{len(failures['strict'])}**",
        f"- Tolerant failures: **{len(failures['tolerant'])}**",
        f"- Tier 2 blocked: **{len(failures['gate'])}**",
        "- Detail per kueri tersedia di `benchmark_raw_traces.jsonl`.",
    ]
    (output_dir / "benchmark_summary.md").write_text(
        "\n".join(summary_lines) + "\n", encoding="utf-8"
    )

    readme = [
        "# Exp-044: Course Route Sample\n",
        "## Tujuan",
        "Memverifikasi bahwa perbaikan gate regulasi/SOP tidak menggeser rute kueri silabus "
        "ke `SKS_CALCULATION`, `REGULATION_SOP`, atau false refusal.\n",
        "## Metodologi",
        "- Sampel 100 QA: 20 per prodi; 5 QA silabus pilihan per prodi yang memiliki katalog pilihan, "
        "sisanya silabus wajib. Teknik Industri tidak memiliki MK pilihan di katalog sehingga "
        "seluruh 20 kuerinya berasal dari silabus wajib.",
        f"- Seed tetap `{DEFAULT_SEED}`; sampler deterministik, ID sampel disimpan di `sample_ids.json`.",
        "- Setiap `source_id` dipetakan ke katalog melalui prodi eksplisit di pertanyaan atau kode unik.",
        "- Satu embedding bersama per kueri; Tier 2 dan System-1 Decider memakai vektor yang sama.",
        "- Tidak ada generasi jawaban; pengukuran hanya routing, gate, dan latensi.",
        "- Tolerant match mengikuti baseline exp-039: `COURSE_DISCOVERY`, `PREREQUISITE`, "
        "`DEGREE_PLANNING`; strict match hanya `COURSE_DISCOVERY`.\n",
        "## Artefak",
        "- `sample_ids.json`",
        "- `benchmark_summary.md`",
        "- `benchmark_metrics.csv`",
        "- `benchmark_results.json`",
        "- `benchmark_raw_traces.jsonl`",
        "\n## Reproduksi",
        "```bash",
        "uv run --env-file .env python scripts/evaluate_course_route_sample.py",
        "```",
    ]
    (output_dir / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gt-path", type=Path, default=DEFAULT_GT_PATH)
    parser.add_argument("--catalog-path", type=Path, default=DEFAULT_CATALOG_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--embed-model", default=os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe"))
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--per-prodi", type=int, default=DEFAULT_PER_PRODI)
    parser.add_argument("--pilihan-per-prodi", type=int, default=DEFAULT_PILIHAN_PER_PRODI)
    args = parser.parse_args()

    gt_items = json.loads(args.gt_path.read_text(encoding="utf-8"))
    catalog = json.loads(args.catalog_path.read_text(encoding="utf-8"))
    sample, metadata = build_course_sample(
        gt_items,
        catalog,
        seed=args.seed,
        per_prodi=args.per_prodi,
        pilihan_per_prodi=args.pilihan_per_prodi,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "sample_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    results = evaluate_sample(sample, args.output_dir, args.embed_model, metadata)
    print(json.dumps(results["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
