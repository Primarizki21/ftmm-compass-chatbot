#!/usr/bin/env python3
"""Generate candidate items for the six-class probe (human verification required).

Seeds come from the 92-item probe traces. For every class below 20 items, the
first seeds by id are paraphrased once by the hosted generator. The output is a
candidate CSV with empty verification columns; nothing enters the ground truth
until a human fills them.
"""

from __future__ import annotations

import csv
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

PROBE_PATH = PROJECT_ROOT / "docs" / "exp-033_jev_router_full_benchmark" / "benchmark_raw_traces.jsonl"
OUT_DIR = PROJECT_ROOT / "docs" / "probe_expansion"
MODEL = os.getenv("LLM_MODEL_NAME", "deepseek-v4.1-flash")
TARGET_PER_CLASS = 20

SYSTEM_PROMPT = (
    "You paraphrase Indonesian student questions about a university academic assistant. "
    "Keep the same intent and the same information need, change the wording and sentence structure, "
    "and do not add new facts. Reply with the paraphrased question only, in Indonesian, without quotes."
)

GenerateFn = Callable[[str], str]


def load_probe(path: Path = PROBE_PATH) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    probe = [row for row in rows if row.get("source") != "exp-026"]
    assert len(probe) == 92, len(probe)
    return [{"id": str(row["id"]), "query": row["query"], "label": row["expected"]} for row in probe]


def select_seeds(rows: list[dict[str, Any]], target: int = TARGET_PER_CLASS) -> list[dict[str, Any]]:
    support = Counter(row["label"] for row in rows)
    selected = []
    for label in sorted(support):
        needed = max(0, target - support[label])
        pool = sorted((row for row in rows if row["label"] == label), key=lambda row: row["id"])
        selected.extend(pool[:needed])
    return selected


def clean_candidate(text: str, seed: str) -> str | None:
    candidate = re.sub(r"^\s*(?:question|pertanyaan)\s*:\s*", "", text.strip(), flags=re.IGNORECASE)
    candidate = candidate.strip().strip('"').strip("'").splitlines()[0].strip() if candidate.strip() else ""
    if len(candidate) < 15 or candidate.lower() == seed.lower():
        return None
    return candidate


def make_generate_fn() -> GenerateFn:
    client = get_llm_client()

    def generate(seed: str) -> str:
        response = client.chat(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": seed},
            ],
            model=MODEL,
            options={"temperature": 0.7, "num_predict": 128},
        )
        return response.message.content if hasattr(response, "message") else str(response)

    return generate


def run(seeds: list[dict[str, Any]], generate_fn: GenerateFn) -> list[dict[str, Any]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    checkpoint = OUT_DIR / "_checkpoint.jsonl"
    done: dict[str, dict[str, Any]] = {}
    if checkpoint.exists():
        for line in checkpoint.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                done[row["seed_id"]] = row
    candidates = []
    started = time.perf_counter()
    for index, seed in enumerate(seeds, start=1):
        if seed["id"] in done:
            candidates.append(done[seed["id"]])
            continue
        raw = generate_fn(seed["query"])
        candidate = clean_candidate(raw, seed["query"])
        row = {
            "seed_id": seed["id"],
            "class": seed["label"],
            "seed_query": seed["query"],
            "candidate_query": candidate or "",
            "generated": candidate is not None,
        }
        with checkpoint.open("a") as handle:
            handle.write(json.dumps(row) + "\n")
        candidates.append(row)
        elapsed = time.perf_counter() - started
        eta = elapsed / index * (len(seeds) - index)
        print(
            f"\r[{index}/{len(seeds)}] {index / len(seeds) * 100:5.1f}% "
            f"{seed['label']:<18} ok={sum(1 for c in candidates if c['generated'])} ETA={eta:4.0f}s",
            end="",
            flush=True,
        )
    print()
    return candidates


def write_csv(candidates: list[dict[str, Any]]) -> Path:
    path = OUT_DIR / "candidates.csv"
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["candidate_id", "seed_id", "class", "seed_query", "candidate_query", "verified", "verifier_notes"],
        )
        writer.writeheader()
        for index, row in enumerate(candidates, start=1):
            writer.writerow(
                {
                    "candidate_id": f"PC-{index:03d}",
                    "seed_id": row["seed_id"],
                    "class": row["class"],
                    "seed_query": row["seed_query"],
                    "candidate_query": row["candidate_query"],
                    "verified": "",
                    "verifier_notes": "" if row["generated"] else "generation failed or empty",
                }
            )
    return path


def main() -> None:
    seeds = select_seeds(load_probe())
    candidates = run(seeds, make_generate_fn())
    path = write_csv(candidates)
    (OUT_DIR / "README.md").write_text(
        "# Probe Expansion Candidates\n\n"
        "Kandidat parafrasa untuk memperbesar probe 6 kelas dari 92 item.\n\n"
        "- Setiap baris mewarisi kelas dari seed, tetapi **belum terverifikasi**.\n"
        "- Isi kolom `verified` dengan `yes`/`no` setelah manusia memeriksa bahwa parafrasa "
        "mempertahankan intent dan kelas.\n"
        "- Hanya baris `verified=yes` yang boleh masuk ground truth.\n"
    )
    print(f"wrote {path.relative_to(PROJECT_ROOT)} ({len(candidates)} candidates)")


if __name__ == "__main__":
    main()
