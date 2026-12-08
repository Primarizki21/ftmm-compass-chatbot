#!/usr/bin/env python3
"""Build the 50-item human adequacy sheet for the Hybrid run (Exp-046 traces)."""

from __future__ import annotations

import csv
import json
import random
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GT_PATH = PROJECT_ROOT / "data" / "ground_truth" / "gt_master.json"
CATALOG_PATH = PROJECT_ROOT / "data" / "courses_catalog.json"
TRACES_PATH = PROJECT_ROOT / "docs" / "exp-046_e2e_full_449_revalidation" / "benchmark_raw_traces.jsonl"
OUT_DIR = PROJECT_ROOT / "docs" / "human_eval"
SEED = 42
PER_PRODI = 6
REGULATION = 15
PROCEDURE = 5


def sample_items() -> list[dict[str, str]]:
    references = {str(row["id"]): row for row in json.loads(GT_PATH.read_text())}
    prodi_by_code = {row["kode_mk"]: row["program_studi"] for row in json.loads(CATALOG_PATH.read_text())}
    traces = [json.loads(line) for line in TRACES_PATH.read_text().splitlines() if line.strip()]

    pools: dict[str, list[dict[str, str]]] = defaultdict(list)
    for trace in traces:
        item = references[str(trace["id"])]
        answer = trace["architectures"]["Hybrid RAG-CAG"].get("answer", "")
        row = {
            "item_id": str(trace["id"]),
            "source_type": item["source_type"],
            "question": item["question"],
            "reference_answer": item["answer"],
            "system_answer": answer,
        }
        if "Regulasi" in item["source_type"]:
            pools["regulation"].append(row)
        elif "SOP" in item["source_type"]:
            pools["procedure"].append(row)
        else:
            pools[f"prodi:{prodi_by_code[item['source_id']]}"].append(row)

    rng = random.Random(SEED)
    selected: list[dict[str, str]] = []
    for prodi in sorted(key for key in pools if key.startswith("prodi:")):
        selected.extend(rng.sample(pools[prodi], PER_PRODI))
    selected.extend(rng.sample(pools["regulation"], REGULATION))
    selected.extend(rng.sample(pools["procedure"], PROCEDURE))

    for index, row in enumerate(selected, start=1):
        row["sheet_id"] = f"HE-{index:02d}"
    return selected


def write_sheet(items: list[dict[str, str]]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fields = [
        "sheet_id",
        "item_id",
        "source_type",
        "question",
        "reference_answer",
        "system_answer",
        "correctness_1_5",
        "completeness_1_5",
        "clarity_1_5",
        "rater",
        "notes",
    ]
    with (OUT_DIR / "items.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for item in items:
            writer.writerow({**item, "correctness_1_5": "", "completeness_1_5": "", "clarity_1_5": "", "rater": "", "notes": ""})


def write_rubric() -> None:
    (OUT_DIR / "README.md").write_text(
        "# Human Adequacy Evaluation\n\n"
        "50 item terstratifikasi dari run Hybrid 449: 30 silabus (6 per prodi), 15 regulasi, 5 SOP.\n\n"
        "## Rubrik (skala 1-5)\n\n"
        "| Skor | Correctness | Completeness | Clarity |\n"
        "|---|---|---|---|\n"
        "| 5 | Seluruh fakta benar dan sesuai referensi | Semua bagian pertanyaan terjawab | Langsung, terstruktur, tanpa ambigu |\n"
        "| 4 | Benar dengan detail kecil hilang | Satu detail kecil hilang | Jelas dengan sedikit redundansi |\n"
        "| 3 | Sebagian benar, ada satu kesalahan | Setengah kebutuhan terjawab | Bisa dipahami tetapi berbelit |\n"
        "| 2 | Banyak kesalahan faktual | Sebagian besar kebutuhan tidak terjawab | Membingungkan |\n"
        "| 1 | Salah atau menyesatkan | Tidak menjawab | Tidak terbaca |\n\n"
        "## Prosedur\n\n"
        "1. Setiap item dinilai minimal dua penilai independen tanpa melihat skor penilai lain.\n"
        "2. Isi `rater` dengan inisial penilai dan `notes` untuk alasan skor rendah.\n"
        "3. Hitung kesepakatan antar-penilai (Cohen's kappa atau ICC) sebelum merata-ratakan.\n"
        "4. Jangan mengubah `system_answer` atau `reference_answer`; kolom itu bukti.\n"
    )


def main() -> None:
    items = sample_items()
    assert len(items) == 50, len(items)
    write_sheet(items)
    write_rubric()
    print(f"wrote {OUT_DIR.relative_to(PROJECT_ROOT)} ({len(items)} items)")


if __name__ == "__main__":
    main()
