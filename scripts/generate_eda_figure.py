"""Generate the corpus-composition figure for the paper (paper/figures/eda_corpus.png)."""

import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
GT_PATH = ROOT / "data" / "ground_truth" / "gt_master.json"
CATALOG_PATH = ROOT / "data" / "courses_catalog.json"
OUT_PATH = ROOT / "paper" / "figures" / "eda_corpus.png"

SOURCE_LABELS = {
    "Silabus Wajib": "Compulsory\nsyllabus",
    "Silabus Pilihan": "Elective\nsyllabus",
    "Regulasi Akademik": "Academic\nregulation",
    "SOP Layanan": "Service\nprocedure",
}
SOURCE_ORDER = list(SOURCE_LABELS)

PRODI_LABELS = {
    "S1 Rekayasa Nanoteknologi": "Nanotech. Eng.",
    "Teknik Elektro": "Electrical Eng.",
    "Teknik Robotika dan Kecerdasan Buatan": "Robotics & AI",
    "Teknologi Sains Data": "Data Science",
    "Teknik Industri": "Industrial Eng.",
}


def main() -> None:
    items = json.loads(GT_PATH.read_text())
    source_counts = Counter(row["source_type"] for row in items)
    assert sum(source_counts.values()) == 449, source_counts

    catalog = json.loads(CATALOG_PATH.read_text())
    prodi_counts = Counter(row["program_studi"] for row in catalog)
    assert sum(prodi_counts.values()) == 369, prodi_counts
    assert set(prodi_counts) == set(PRODI_LABELS), set(prodi_counts) ^ set(PRODI_LABELS)

    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4), dpi=300)

    ax = axes[0]
    values = [source_counts[s] for s in SOURCE_ORDER]
    bars = ax.bar(range(len(values)), values, color="#4C72B0", width=0.65)
    ax.set_xticks(range(len(values)), [SOURCE_LABELS[s] for s in SOURCE_ORDER])
    ax.set_ylabel("Items")
    ax.set_title("(a) Evaluation items by source type", fontsize=10)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 6, str(value), ha="center", fontsize=8)

    ax = axes[1]
    order = [p for p in PRODI_LABELS if p in prodi_counts]
    values = [prodi_counts[p] for p in order]
    bars = ax.bar(range(len(values)), values, color="#55A868", width=0.65)
    ax.set_xticks(range(len(values)), [PRODI_LABELS[p] for p in order], rotation=30, ha="right")
    ax.set_ylabel("Courses")
    ax.set_title("(b) Syllabus items per study programme", fontsize=10)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 2, str(value), ha="center", fontsize=8)

    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_ylim(0, max(ax.get_ylim()[1] * 1.15, 1))

    fig.tight_layout()
    fig.savefig(OUT_PATH, bbox_inches="tight")
    print(f"wrote {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
