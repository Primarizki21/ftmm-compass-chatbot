#!/usr/bin/env python3
"""Build papers/LITERATURE_INDEX.md from the PDF/Markdown pairs in papers/.

The index is the single entry point for agents: every row links to the
agent-readable Markdown and the original PDF, and the workflow at the top
explains how to add a new paper.
"""

from __future__ import annotations

import re
from pathlib import Path

PAPERS_DIR = Path(__file__).resolve().parent
OUTPUT = PAPERS_DIR / "LITERATURE_INDEX.md"
EXCLUDE = {"README.md", "LITERATURE_INDEX.md"}

YEAR_OVERRIDES = {
    "2506.00054_rag_comprehensive_survey": "2025",
    "2501.09136_agentic_rag_survey": "2025",
    "2601.07711_is_agentic_rag_worth_it": "2026",
    "2501.01880_long_context_vs_rag": "2025",
    "2501.13958_graphrag_survey": "2025",
    "2611.30181_rag_agentic_era_survey": "2026",
    "2504.14891_rag_evaluation_survey": "2025",
    "2025.emnlp-main.1656_stronger_baselines_rag": "2025",
    "2310.11511_self_rag": "2023",
    "2401.15884_corrective_rag": "2024",
}


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    meta: dict[str, str] = {}
    for line in text[3:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    return meta


def first_heading(text: str) -> str:
    match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return match.group(1).strip() if match else "-"


def infer_year(stem: str) -> str:
    if stem in YEAR_OVERRIDES:
        return YEAR_OVERRIDES[stem]
    match = re.match(r"(20\d{2})", stem)
    if match and 2017 <= int(match.group(1)) <= 2026:
        return match.group(1)
    # arXiv-style YYMM prefix, e.g. 1703.05175 -> 2017.
    match = re.match(r"(\d{2})\d{2}\.", stem)
    if match and 17 <= int(match.group(1)) <= 26:
        return str(2000 + int(match.group(1)))
    match = re.search(r"(20\d{2})", stem)
    if match and 2017 <= int(match.group(1)) <= 2026:
        return match.group(1)
    return "-"


def md_metadata(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    meta = parse_frontmatter(text)
    title = meta.get("title") or first_heading(text)
    author = meta.get("author", "").strip()
    if not author or author.lower() in {"unknown", "user", "admin"}:
        author = "-"
    return title, author


def main() -> None:
    pdfs = {p.stem: p for p in PAPERS_DIR.glob("*.pdf")}
    mds = {p.stem: p for p in PAPERS_DIR.glob("*.md") if p.name not in EXCLUDE}
    stems = sorted(set(pdfs) | set(mds))

    both = sum(1 for s in stems if s in pdfs and s in mds)
    pdf_only = sum(1 for s in stems if s in pdfs and s not in mds)
    md_only = sum(1 for s in stems if s in mds and s not in pdfs)

    lines = [
        "# Literature Index — PDF & Agent-Readable Markdown",
        "",
        "Index tunggal untuk seluruh paper di `papers/`. Setiap baris menautkan",
        "Markdown yang mudah dibaca agen dan PDF aslinya.",
        "",
        "## Workflow: menambah paper baru",
        "",
        "1. Simpan PDF ke `papers/<id>_<slug>.pdf` (contoh: `2501.09136_agentic_rag_survey.pdf`).",
        "2. Konversi PDF menjadi Markdown:",
        "",
        "   ```bash",
        "   uv run python papers/extract_paper_to_md.py papers/<nama_file>.pdf",
        "   # atau seluruh PDF di papers/:",
        "   uv run python papers/extract_paper_to_md.py --all-in-papers",
        "   ```",
        "",
        "3. Periksa `title` dan `author` di frontmatter Markdown; koreksi jika ekstraksi meleset.",
        "4. Regenerasi index ini:",
        "",
        "   ```bash",
        "   uv run python papers/build_literature_index.py",
        "   ```",
        "",
        "5. Tambahkan entri 5 kolom ke `data/ground_truth/literatur.json`",
        "   (`judul`, `penulis`, `tahun`, `abstrak`, `artinya untuk project ini`).",
        "6. Jika paper memperkuat pilar arsitektur, tambahkan baris ke matriks di `papers/README.md`.",
        "",
        "Catatan: PDF binary di-gitignore; Markdown, index, dan script di",
        "`papers/` di-track agar agen punya lapisan yang bisa dibaca.",
        "",
        f"**Status:** {len(stems)} paper — {both} PDF+MD, {md_only} MD-only, {pdf_only} PDF-only.",
        "",
        "| # | Paper (MD) | PDF | Judul | Penulis | Tahun | Status |",
        "|---:|---|---|---|---|---:|---|",
    ]

    for idx, stem in enumerate(stems, 1):
        md = mds.get(stem)
        pdf = pdfs.get(stem)
        if md:
            title, author = md_metadata(md)
            title = title.replace("|", "\\|")
            author = author.replace("|", "\\|")
        else:
            title, author = "-", "-"
        md_link = f"[{stem}]({md.name})" if md else "-"
        pdf_link = f"[PDF]({pdf.name})" if pdf else "-"
        if md and pdf:
            status = "PDF + MD"
        elif md:
            status = "MD only"
        else:
            status = "PDF only"
        lines.append(
            f"| {idx} | {md_link} | {pdf_link} | {title} | {author} | "
            f"{infer_year(stem)} | {status} |"
        )

    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(stems)} papers, {both} paired)")


if __name__ == "__main__":
    main()
