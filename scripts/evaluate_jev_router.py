#!/usr/bin/env python3
"""Evaluasi routing Jev 1.14 pada set berlabel 6 kelas dan 2 kelas GT_MASTER."""

import argparse
import csv
import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.decider import DecisionCategory, PROTOTYPES, System1Decider
from src.engine.jev_decider import JEV_ROUTE_CRITERIA

DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "docs" / "exp-033_jev_router_full_benchmark"
EXP011 = (
    PROJECT_ROOT
    / "docs"
    / "exp-011_system1_decider_evaluation"
    / "benchmark_raw_traces.jsonl"
)
EXP026 = (
    PROJECT_ROOT
    / "docs"
    / "exp-026_recalibrated_decider_and_holistic_generation"
    / "benchmark_raw_traces.jsonl"
)
SIX_CLASSES = [
    "CHAT_ONLY",
    "PREREQUISITE",
    "SKS_CALCULATION",
    "DEGREE_PLANNING",
    "COURSE_DISCOVERY",
    "REGULATION_SOP",
]


def load_six_class_rows() -> list[dict]:
    rows = []
    for line in EXP011.read_text().splitlines():
        record = json.loads(line)
        rows.append(
            {
                "id": record["id"],
                "query": record["query"],
                "expected": record["category"],
                "source": "exp-011",
            }
        )
    for index, query in enumerate(PROTOTYPES[DecisionCategory.REGULATION_SOP], 1):
        rows.append(
            {
                "id": f"SOP-{index:02d}",
                "query": query,
                "expected": "REGULATION_SOP",
                "source": "sop-prototype",
            }
        )
    return rows


def load_two_class_rows() -> list[dict]:
    rows = []
    for line in EXP026.read_text().splitlines():
        record = json.loads(line)
        expected = record.get("expected_route")
        if expected not in ("COURSE_DISCOVERY", "REGULATION_SOP"):
            continue
        rows.append(
            {
                "id": record["id"],
                "query": record["question"],
                "expected": expected,
                "source": "exp-026",
            }
        )
    return rows


def _run_one(row: dict, decider: System1Decider) -> dict:
    zero_vec = np.zeros(768, dtype=np.float32)
    started = time.perf_counter()
    try:
        result = decider.decide(row["query"], query_vec=zero_vec)
        predicted = result.category.value
        confidence = result.confidence
        margin = result.margin
        probabilities = result.scores
        latency_ms = result.latency_ms
        cost_usd = result.cost_usd
        backend = result.backend
    except Exception:
        predicted = "ERROR"
        confidence = 0.0
        margin = 0.0
        probabilities = {}
        latency_ms = (time.perf_counter() - started) * 1000.0
        cost_usd = 0.0
        backend = "error"
    return {
        **row,
        "predicted": predicted,
        "confidence": confidence,
        "margin": margin,
        "probabilities": probabilities,
        "latency_ms": latency_ms,
        "cost_usd": cost_usd,
        "backend": backend,
        "is_fallback": backend != "jev",
    }


def run_rows(
    rows: list[dict], decider: System1Decider, label: str, trace_path: Path
) -> list[dict]:
    from concurrent.futures import ThreadPoolExecutor, as_completed

    results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=4) as pool, trace_path.open(
        "a", encoding="utf-8"
    ) as handle:
        futures = {
            pool.submit(_run_one, row, decider): index
            for index, row in enumerate(rows)
        }
        for completed, future in enumerate(as_completed(futures), 1):
            index = futures[future]
            trace = future.result()
            results[index] = trace
            handle.write(json.dumps(trace, ensure_ascii=False) + "\n")
            handle.flush()
            print(
                f"\r{label} {completed}/{len(rows)} predicted={trace['predicted']}",
                end="",
                flush=True,
            )
    print()
    return [results[index] for index in range(len(rows))]


def evaluate(traces: list[dict], labels: list[str]) -> dict:
    confusion: dict[str, Counter] = {
        expected: Counter() for expected in labels
    }
    for trace in traces:
        expected = trace["expected"]
        predicted = trace["predicted"]
        confusion.setdefault(expected, Counter())[predicted] += 1

    total = sum(sum(counter.values()) for counter in confusion.values())
    correct = sum(counter[expected] for expected, counter in confusion.items())
    per_class = {}
    for label in labels:
        tp = confusion[label][label]
        fp = sum(
            counter[label]
            for expected, counter in confusion.items()
            if expected != label
        )
        fn = sum(
            value for predicted, value in confusion[label].items() if predicted != label
        )
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {
            "support": sum(confusion[label].values()),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
    macro_f1 = sum(item["f1"] for item in per_class.values()) / len(labels) if labels else 0.0
    latencies = [trace["latency_ms"] for trace in traces]
    return {
        "n": total,
        "accuracy": round(correct / total, 4) if total else 0.0,
        "macro_f1": round(macro_f1, 4),
        "per_class": per_class,
        "confusion": {key: dict(value) for key, value in confusion.items()},
        "latency_p50_ms": round(statistics.median(latencies), 2) if latencies else 0.0,
        "latency_p95_ms": round(float(np.percentile(latencies, 95)), 2) if latencies else 0.0,
        "fallback_rate": round(
            sum(1 for trace in traces if trace["is_fallback"]) / total, 4
        )
        if total
        else 0.0,
        "total_cost_usd": round(sum(trace["cost_usd"] for trace in traces), 6),
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_summary(path: Path, results: dict) -> None:
    six = results["six_class"]
    two = results["two_class"]
    lines = [
        "# Jev 1.14 Router Benchmark",
        "",
        "Evaluasi live router Jev pada set berlabel; centroid tidak diukur sebagai pembanding.",
        "",
        "## Ringkasan",
        "",
        "| Dataset | n | Accuracy | Macro F1 | P50 (ms) | P95 (ms) | Fallback | Biaya (USD) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        f"| 6 kelas | {six['n']} | {six['accuracy']:.4f} | {six['macro_f1']:.4f} | {six['latency_p50_ms']} | {six['latency_p95_ms']} | {six['fallback_rate']:.4f} | {six['total_cost_usd']:.6f} |",
        f"| GT_MASTER 2 kelas | {two['n']} | {two['accuracy']:.4f} | {two['macro_f1']:.4f} | {two['latency_p50_ms']} | {two['latency_p95_ms']} | {two['fallback_rate']:.4f} | {two['total_cost_usd']:.6f} |",
        "",
        "## Per Kelas (6 kelas)",
        "",
        "| Kelas | Support | Precision | Recall | F1 |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, item in six["per_class"].items():
        lines.append(
            f"| {label} | {item['support']} | {item['precision']:.4f} | {item['recall']:.4f} | {item['f1']:.4f} |"
        )
    lines += [
        "",
        "## Confusion Matrix (6 kelas)",
        "",
        "| Expected \\ Predicted | " + " | ".join(SIX_CLASSES + ["FALLBACK_ALL", "ERROR"]) + " |",
        "|---|" + "---|" * (len(SIX_CLASSES) + 2),
    ]
    for expected in SIX_CLASSES:
        row = six["confusion"].get(expected, {})
        values = [str(row.get(label, 0)) for label in SIX_CLASSES + ["FALLBACK_ALL", "ERROR"]]
        lines.append(f"| {expected} | " + " | ".join(values) + " |")
    lines += [
        "",
        "## Catatan",
        "",
        "- Model: `jev-1.14` melalui endpoint OpenCode Go.",
        "- Tidak ada fallback centroid yang aktif selama Jev sehat; `fallback_rate` mengukur kegagalan live.",
        "- Biaya memakai `usage.opencode.list_cost` dari respons API.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_existing_traces(trace_path: Path) -> list[dict]:
    if not trace_path.exists():
        return []
    traces = []
    for line in trace_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            traces.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return traces


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    decider = System1Decider(backend="jev")
    decider._initialized = True  # Jev tidak membaca centroid; hindari embedding prototype.
    decider.centroid_matrix = np.zeros((6, 768), dtype=np.float32)
    decider.exemplar_matrix = None
    decider.exemplar_cat_indices = None

    print("Memuat set 6 kelas...", flush=True)
    six_rows = load_six_class_rows()
    print("Memuat set GT_MASTER 2 kelas...", flush=True)
    two_rows = load_two_class_rows()

    trace_path = output_dir / "benchmark_raw_traces.jsonl"
    existing = load_existing_traces(trace_path)
    existing_ids = {trace["id"] for trace in existing}
    six_pending = [row for row in six_rows if row["id"] not in existing_ids]
    two_pending = [row for row in two_rows if row["id"] not in existing_ids]
    print(
        f"Resume: {len(existing)} trace tersimpan, "
        f"{len(six_pending)} 6-kelas dan {len(two_pending)} 2-kelas tersisa.",
        flush=True,
    )

    if six_pending:
        run_rows(six_pending, decider, "6kelas", trace_path)
    if two_pending:
        run_rows(two_pending, decider, "2kelas", trace_path)

    all_traces = load_existing_traces(trace_path)
    six_traces = [trace for trace in all_traces if trace["source"] != "exp-026"]
    two_traces = [trace for trace in all_traces if trace["source"] == "exp-026"]

    results = {
        "model": decider.jev_client.model,
        "endpoint": decider.jev_client.base_url,
        "route_criteria": JEV_ROUTE_CRITERIA,
        "six_class": evaluate(six_traces, SIX_CLASSES),
        "two_class": evaluate(two_traces, ["COURSE_DISCOVERY", "REGULATION_SOP"]),
    }

    (output_dir / "benchmark_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    rows = []
    for dataset, payload in (("six_class", results["six_class"]), ("two_class", results["two_class"])):
        rows.append({"dataset": dataset, "metric": "n", "value": payload["n"]})
        for metric in ("accuracy", "macro_f1", "latency_p50_ms", "latency_p95_ms", "fallback_rate", "total_cost_usd"):
            rows.append({"dataset": dataset, "metric": metric, "value": payload[metric]})
        for label, item in payload["per_class"].items():
            for metric, value in item.items():
                rows.append({"dataset": dataset, "metric": f"{label}.{metric}", "value": value})
    write_csv(output_dir / "benchmark_metrics.csv", rows)
    write_summary(output_dir / "benchmark_summary.md", results)
    (output_dir / "README.md").write_text(
        f"# Jev Router Benchmark: {output_dir.name}\n\n"
        "Jalankan: `uv run --env-file .env python scripts/evaluate_jev_router.py`\n\n"
        "Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, "
        "`benchmark_results.json`, `benchmark_raw_traces.jsonl`.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: results[key]["accuracy"] for key in ("six_class", "two_class")}, indent=2))


if __name__ == "__main__":
    main()
