#!/usr/bin/env python3
"""LLM router baseline on the 92-item six-class probe and the 449-item routing set (Exp-049).

The baseline is the same hosted generator used as a renderer, prompted to
return one route label and a confidence. It is compared with the documented
Jev routing accuracy on the same sets.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.base import get_llm_client

DEFAULT_GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
DEFAULT_PROBE_PATH = PROJECT_ROOT / "docs" / "exp-033_jev_router_full_benchmark" / "benchmark_raw_traces.jsonl"
OUT_DIR = PROJECT_ROOT / "docs" / "exp-049_llm_router_baseline"
MODEL = os.getenv("LLM_MODEL_NAME", "deepseek-v4.1-flash")

LABELS = [
    "CHAT_ONLY",
    "PREREQUISITE",
    "SKS_CALCULATION",
    "DEGREE_PLANNING",
    "COURSE_DISCOVERY",
    "REGULATION_SOP",
]
PROBE_LABELS = LABELS
FULL_LABELS = ["COURSE_DISCOVERY", "REGULATION_SOP"]
REFERENCE = {"probe_accuracy_pct": 96.74, "full_accuracy_pct": 99.78}

SYSTEM_PROMPT = (
    "You are the router of an academic assistant. Classify the student query into exactly one of: "
    + ", ".join(LABELS)
    + ". Reply with one JSON object only: {\"label\": \"<class>\", \"confidence\": <number between 0 and 1>}. "
    "Do not explain."
)

RouterFn = Callable[[str], tuple[str | None, float, float, dict[str, int]]]


def expected_route(source_type: str) -> str:
    normalized = (source_type or "").lower()
    if "regulasi" in normalized or "sop" in normalized:
        return "REGULATION_SOP"
    return "COURSE_DISCOVERY"


def parse_router_response(text: str) -> tuple[str | None, float]:
    if not text:
        return None, 0.0
    cleaned = re.sub(r"```(?:json)?", "", text).strip()
    match = re.search(r"\{.*?\}", cleaned, re.DOTALL)
    if not match:
        return None, 0.0
    try:
        payload = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None, 0.0
    label = str(payload.get("label", "")).strip().upper()
    if label not in LABELS:
        return None, 0.0
    try:
        confidence = min(max(float(payload.get("confidence", 0.0)), 0.0), 1.0)
    except (TypeError, ValueError):
        confidence = 0.0
    return label, confidence


def macro_f1(expected: list[str], predicted: list[str | None], labels: list[str]) -> float:
    scores = []
    for label in labels:
        tp = sum(1 for e, p in zip(expected, predicted) if e == label and p == label)
        fp = sum(1 for e, p in zip(expected, predicted) if e != label and p == label)
        fn = sum(1 for e, p in zip(expected, predicted) if e == label and p != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        scores.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    return sum(scores) / len(scores) if scores else 0.0


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round(pct / 100.0 * (len(ordered) - 1)))))
    return ordered[index]


def summarise(records: list[dict[str, Any]], labels: list[str]) -> dict[str, Any]:
    expected = [row["expected"] for row in records]
    predicted = [row["predicted"] for row in records]
    latencies = [row["latency_ms"] for row in records]
    correct = sum(1 for e, p in zip(expected, predicted) if e == p)
    by_stratum: dict[str, dict[str, float]] = {}
    for label in labels:
        rows = [row for row in records if row["expected"] == label]
        if rows:
            by_stratum[label] = {
                "n": len(rows),
                "accuracy_pct": round(sum(1 for row in rows if row["predicted"] == label) / len(rows) * 100.0, 2),
            }
    return {
        "n": len(records),
        "accuracy_pct": round(correct / len(records) * 100.0, 2) if records else 0.0,
        "macro_f1": round(macro_f1(expected, predicted, labels), 4),
        "label_support": dict(Counter(expected)),
        "by_stratum": by_stratum,
        "latency_p50_ms": round(_percentile(latencies, 50), 2),
        "latency_p95_ms": round(_percentile(latencies, 95), 2),
        "invalid_responses": sum(1 for row in records if row["predicted"] is None),
        "prompt_tokens": sum(row["prompt_tokens"] for row in records),
        "completion_tokens": sum(row["completion_tokens"] for row in records),
        "model": MODEL,
        "reference_jev": REFERENCE,
    }


def call_router(client: Any, query: str) -> tuple[str | None, float, float, dict[str, int]]:
    started = time.perf_counter()
    response = client.chat(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
        model=MODEL,
        options={"temperature": 0.0, "num_predict": 64},
    )
    latency_ms = (time.perf_counter() - started) * 1000.0
    text = response.message.content if hasattr(response, "message") else str(response)
    usage = (getattr(response, "raw_response", None) or {}).get("usage", {})
    tokens = {
        "prompt_tokens": int(usage.get("prompt_tokens", 0) or 0),
        "completion_tokens": int(usage.get("completion_tokens", 0) or 0),
    }
    label, confidence = parse_router_response(text)
    return label, confidence, latency_ms, tokens


def load_probe(path: Path) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    probe = [row for row in rows if row.get("source") != "exp-026"]
    support = Counter(row["expected"] for row in probe)
    assert len(probe) == 92, len(probe)
    assert support == Counter({label: 32 if label == "REGULATION_SOP" else 12 for label in LABELS}), support
    return [{"id": str(row["id"]), "query": row["query"], "expected": row["expected"]} for row in probe]


def load_full(path: Path) -> list[dict[str, Any]]:
    rows = json.loads(path.read_text())
    return [
        {"id": str(row["id"]), "query": row["question"], "expected": expected_route(row["source_type"])}
        for row in rows
    ]


def run_set(
    name: str,
    items: list[dict[str, Any]],
    router_fn: RouterFn,
    checkpoint_path: Path | None = None,
) -> list[dict[str, Any]]:
    done: dict[str, dict[str, Any]] = {}
    if checkpoint_path and checkpoint_path.exists():
        for line in checkpoint_path.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                done[row["key"]] = row
    records: list[dict[str, Any]] = []
    started = time.perf_counter()
    for index, item in enumerate(items, start=1):
        key = f"{name}:{item['id']}"
        if key in done:
            records.append(done[key])
            continue
        label, confidence, latency_ms, tokens = router_fn(item["query"])
        record = {
            "key": key,
            "set": name,
            "id": item["id"],
            "query": item["query"],
            "expected": item["expected"],
            "predicted": label,
            "confidence": confidence,
            "latency_ms": latency_ms,
            **tokens,
        }
        records.append(record)
        if checkpoint_path:
            with checkpoint_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
        elapsed = time.perf_counter() - started
        eta = elapsed / index * (len(items) - index)
        correct = sum(1 for row in records if row["expected"] == row["predicted"])
        print(
            f"\r[{name} {index}/{len(items)}] {index / len(items) * 100:5.1f}% "
            f"acc={correct / len(records) * 100:5.1f}% last={latency_ms:6.0f}ms ETA={eta:5.0f}s",
            end="",
            flush=True,
        )
    print()
    return records


def write_artifacts(records_by_set: dict[str, list[dict[str, Any]]], summaries: dict[str, dict[str, Any]]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_records = [row for rows in records_by_set.values() for row in rows]
    with (OUT_DIR / "benchmark_metrics.csv").open("w") as handle:
        handle.write("set,id,expected,predicted,confidence,latency_ms,prompt_tokens,completion_tokens\n")
        for row in all_records:
            handle.write(
                f"{row['set']},{row['id']},{row['expected']},{row['predicted']},{row['confidence']:.4f},"
                f"{row['latency_ms']:.2f},{row['prompt_tokens']},{row['completion_tokens']}\n"
            )
    with (OUT_DIR / "benchmark_raw_traces.jsonl").open("w") as handle:
        for row in all_records:
            handle.write(json.dumps(row) + "\n")
    (OUT_DIR / "benchmark_results.json").write_text(json.dumps(summaries, indent=2) + "\n")
    (OUT_DIR / "benchmark_summary.md").write_text(render_summary(summaries))
    (OUT_DIR / "README.md").write_text(render_readme(summaries))


def render_summary(summaries: dict[str, dict[str, Any]]) -> str:
    probe = summaries["probe_6class"]
    full = summaries["full_449"]
    return (
        "# Ringkasan Benchmark: Baseline Router LLM\n\n"
        f"Model: `{MODEL}`. Prompt klasifikasi tanpa skema tool; output JSON label + confidence.\n\n"
        "| Himpunan | n | Akurasi | Macro F1 | P50 (ms) | P95 (ms) | Respons invalid |\n"
        "|---|---|---|---|---|---|---|\n"
        f"| Probe 6 kelas | {probe['n']} | {probe['accuracy_pct']:.2f}% | {probe['macro_f1']:.4f} | {probe['latency_p50_ms']:.1f} | {probe['latency_p95_ms']:.1f} | {probe['invalid_responses']} |\n"
        f"| Routing 449 | {full['n']} | {full['accuracy_pct']:.2f}% | {full['macro_f1']:.4f} | {full['latency_p50_ms']:.1f} | {full['latency_p95_ms']:.1f} | {full['invalid_responses']} |\n\n"
        "## Akurasi per stratum (routing 449)\n\n"
        "| Kelas | n | Akurasi |\n|---|---|---|\n"
        + "".join(
            f"| {label} | {stats['n']} | {stats['accuracy_pct']:.2f}% |\n"
            for label, stats in full["by_stratum"].items()
        )
        + "\n## Pembanding Jev (dokumentasi naskah)\n\n"
        f"- Probe 6 kelas: Jev {REFERENCE['probe_accuracy_pct']:.2f}% vs LLM router {probe['accuracy_pct']:.2f}%\n"
        f"- Routing 449: Jev {REFERENCE['full_accuracy_pct']:.2f}% vs LLM router {full['accuracy_pct']:.2f}%\n\n"
        f"Total token: prompt {probe['prompt_tokens'] + full['prompt_tokens']}, "
        f"completion {probe['completion_tokens'] + full['completion_tokens']}.\n"
    )


def render_readme(summaries: dict[str, dict[str, Any]]) -> str:
    return (
        "# Exp-049 - Baseline Router LLM\n\n"
        "## Hipotesis\n\n"
        "Router berbasis LLM generatif (model yang sama dengan renderer) menghasilkan akurasi tinggi "
        "tetapi membayar satu panggilan autoregresif per giliran sebelum jawaban dibuat.\n\n"
        "## Setup\n\n"
        f"- Model: `{MODEL}`, temperature 0, maksimum 64 token output.\n"
        "- Probe 6 kelas: 92 item dari artefak benchmark router (12 per kelas, 32 regulasi/SOP).\n"
        "- Himpunan routing: 449 item GT_MASTER, label harapan dari `source_type`.\n"
        "- Checkpoint per item di `_checkpoint.jsonl`; resume melewati item yang sudah selesai.\n\n"
        "## Artefak\n\n"
        "- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`\n\n"
        "## Batas\n\n"
        "Baseline ini mengukur kualitas label dan biaya latensi/token, bukan kualitas jawaban akhir. "
        "Harga per token tidak dihitung karena tabel harga provider tidak ada di repo.\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gt", type=Path, default=DEFAULT_GT_PATH)
    parser.add_argument("--probe", type=Path, default=DEFAULT_PROBE_PATH)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    checkpoint = OUT_DIR / "_checkpoint.jsonl"
    client = get_llm_client()
    router_fn: RouterFn = lambda query: call_router(client, query)

    probe_items = load_probe(args.probe)
    full_items = load_full(args.gt)
    if args.limit:
        probe_items = probe_items[: args.limit]
        full_items = full_items[: args.limit]

    records_by_set = {
        "probe_6class": run_set("probe_6class", probe_items, router_fn, checkpoint),
        "full_449": run_set("full_449", full_items, router_fn, checkpoint),
    }
    summaries = {
        "probe_6class": summarise(records_by_set["probe_6class"], PROBE_LABELS),
        "full_449": summarise(records_by_set["full_449"], FULL_LABELS),
    }
    write_artifacts(records_by_set, summaries)
    print(json.dumps(summaries, indent=2))
    print(f"wrote {OUT_DIR.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
