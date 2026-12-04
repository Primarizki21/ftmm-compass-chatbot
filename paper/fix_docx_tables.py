#!/usr/bin/env python3
"""Keep DOCX tables on one page and number table/figure captions."""
import re
import sys
import tempfile
import zipfile
from pathlib import Path

KEEP = "<w:keepNext/>"
CANT_SPLIT = "<w:cantSplit/>"
_caption_number = 0
_figure_number = 0


def keep_paragraph_text(paragraph: str) -> str:
    if KEEP in paragraph:
        return paragraph
    if "<w:pPr>" not in paragraph:
        return re.sub(r"(<w:p\b[^>]*>)", rf"\1<w:pPr>{KEEP}</w:pPr>", paragraph, count=1)
    if "<w:pStyle" in paragraph:
        return re.sub(r"(<w:pStyle[^>]*/>)", rf"\1{KEEP}", paragraph, count=1)
    return paragraph.replace("<w:pPr>", f"<w:pPr>{KEEP}", 1)


def keep_paragraph(match: re.Match) -> str:
    return keep_paragraph_text(match.group(0))


def keep_row(match: re.Match) -> str:
    row = match.group(0)
    if "<w:trPr>" in row:
        row = row.replace("<w:trPr>", f"<w:trPr>{CANT_SPLIT}", 1)
    else:
        row = re.sub(r"(<w:tr\b[^>]*>)", rf"\1<w:trPr>{CANT_SPLIT}</w:trPr>", row, count=1)
    return re.sub(r"<w:p\b[^>]*>.*?</w:p>", keep_paragraph, row, flags=re.S)


def keep_table(match: re.Match) -> str:
    table = match.group(0)
    rows = list(re.finditer(r"<w:tr\b[^>]*>.*?</w:tr>", table, re.S))
    if len(rows) < 2:
        return table
    parts, cursor = [], 0
    for row in rows[:-1]:
        parts.append(table[cursor:row.start()])
        parts.append(keep_row(row))
        cursor = row.end()
    parts.append(table[cursor:])
    return "".join(parts)


def number_caption(paragraph: str, prefix: str, number: int) -> str:
    if re.search(rf"<w:t[^>]*>\s*{prefix}\s+\d+\.", paragraph):
        return paragraph
    return re.sub(
        r"(<w:t[^>]*>)(.*?)(</w:t>)",
        lambda m: f"{m.group(1)}{prefix} {number}. {m.group(2)}{m.group(3)}",
        paragraph,
        count=1,
        flags=re.S,
    )


def keep_caption(match: re.Match) -> str:
    global _caption_number, _figure_number
    paragraph = match.group(0)
    if 'w:val="TableCaption"' in paragraph:
        _caption_number += 1
        return keep_paragraph_text(number_caption(paragraph, "Tabel", _caption_number))
    if 'w:val="ImageCaption"' in paragraph:
        _figure_number += 1
        return number_caption(paragraph, "Gambar", _figure_number)
    return paragraph


def verify(path: Path) -> None:
    with zipfile.ZipFile(path) as source:
        document = source.read("word/document.xml").decode("utf-8")
    for table in re.findall(r"<w:tbl>.*?</w:tbl>", document, re.S):
        rows = re.findall(r"<w:tr\b[^>]*>.*?</w:tr>", table, re.S)
        for row in rows[:-1]:
            assert KEEP in row and CANT_SPLIT in row, "table row missing keepNext/cantSplit"
    captions = re.findall(r'<w:p\b[^>]*>(?:(?!</w:p>).)*?w:val="TableCaption".*?</w:p>', document, re.S)
    for number, caption in enumerate(captions, 1):
        assert f"Tabel {number}." in caption, f"caption {number} not numbered"
    figures = re.findall(r'<w:p\b[^>]*>(?:(?!</w:p>).)*?w:val="ImageCaption".*?</w:p>', document, re.S)
    for number, figure in enumerate(figures, 1):
        assert f"Gambar {number}." in figure, f"figure caption {number} not numbered"


def patch(path: Path) -> None:
    global _caption_number, _figure_number
    _caption_number = 0
    _figure_number = 0
    with zipfile.ZipFile(path) as source:
        document = source.read("word/document.xml").decode("utf-8")

    document = re.sub(r"<w:tbl>.*?</w:tbl>", keep_table, document, flags=re.S)
    document = re.sub(r"<w:p\b[^>]*>.*?</w:p>", keep_caption, document, flags=re.S)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx", dir=path.parent) as temp:
        temp_path = Path(temp.name)
    try:
        with zipfile.ZipFile(path) as source, zipfile.ZipFile(temp_path, "w", zipfile.ZIP_DEFLATED) as target:
            for item in source.infolist():
                data = document.encode("utf-8") if item.filename == "word/document.xml" else source.read(item)
                target.writestr(item, data)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    verify(path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: fix_docx_tables.py <laporan.docx>")
    patch(Path(sys.argv[1]))
