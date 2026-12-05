#!/usr/bin/env python3
"""Write the literature registry to data/ground_truth/literatur.csv for offline inspection.

The JSON registry stays the source of truth; the CSV is a derived artifact opened in
Excel/LibreOffice. utf-8-sig keeps Indonesian diacritics readable in Excel.
"""

import csv
import json
from pathlib import Path

LITERATUR_PATH = Path("data/ground_truth/literatur.json")
CSV_PATH = Path("data/ground_truth/literatur.csv")

FIELDS = ["judul", "penulis", "tahun", "abstrak", "artinya untuk project ini"]


def main():
    data = json.loads(LITERATUR_PATH.read_text(encoding="utf-8"))
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({field: row[field] for field in FIELDS} for row in data)
    print(f"{CSV_PATH}: {len(data)} rows + header")


if __name__ == "__main__":
    main()
