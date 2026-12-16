import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

EVAL_CHUNKS = Path("/home/primarizki/project/FTMM_Compass_chatbot_eval/web_kb_categorized/chunks.jsonl")
EVAL_BUKU_TXT = Path("/home/primarizki/project/FTMM_Compass_chatbot_eval/web_kb/pdf/buku-pedoman-2024-2025.txt")
OUTPUT = Path("data/ground_truth/webkb_chunks.json")
PANDUAN_SKRIPSI_2025_TXT = Path("docs/exp-057_panduan_skripsi_2025/panduan_proposal_skripsi_2025_excerpt.txt")
PANDUAN_SKRIPSI_2025_URL = "https://ftmm.unair.ac.id/portal-informasi/skripsi/"

ALLOWED_KATEGORI = {
    "akademik",
    "regulasi",
    "faq",
    "program_studi",
    "profil_fakultas",
    "kemahasiswaan",
    "fasilitas",
    "mutu",
    "penelitian",
    "pengabdian",
    "kerjasama",
    "sdgs",
    "profil_staf",
}

PHONE_RE = re.compile(r"(?:\+62|62|0)8\d{1,2}(?:[\s\-]\d{3,4}){2,3}|0\d{2,3}[\s\-]\d{3,4}[\s\-]\d{3,4}")


def strip_phones(text: str) -> str:
    return PHONE_RE.sub("[nomor dihapus]", text)


def parse_wisuda(txt: str) -> list[dict]:
    start = txt.rfind("BAB XVIII")
    end = txt.find("BAB XIX", start)
    section = txt[start:end]
    parts = re.split(r"(?m)^\s*(18\.\d)\s+(.+?)\s*$", section)
    entries = []
    for i in range(1, len(parts), 3):
        subchapter, heading, body = parts[i], parts[i + 1].strip(), parts[i + 2]
        lines = []
        for line in body.splitlines():
            stripped = line.strip()
            if not stripped or stripped.isdigit():
                continue
            if re.match(r"^\d*\s*PEDOMAN PENDIDIKAN", stripped):
                continue
            lines.append(stripped)
        entries.append(
            {
                "id": f"wisuda_{subchapter.replace('.', '_')}",
                "topic": "wisuda",
                "title": f"{subchapter} {heading.title()}",
                "description": " ".join(lines),
                "step_by_step": "",
                "category": "BAB XVIII Yudisium dan Wisuda",
                "subchapter": subchapter,
                "source_name": "Buku Pedoman Pendidikan UNAIR 2024/2025 BAB XVIII",
                "source_url": "",
            }
        )
    return entries


def parse_panduan_skripsi_2025(txt: str) -> list[dict]:
    entries: list[dict] = []
    for block in re.split(r"^=== ", txt, flags=re.M)[1:]:
        header, _, body = block.partition("\n")
        item_id, _, title = header.partition("|")
        entries.append(
            {
                "id": item_id.strip(),
                "topic": "skripsi",
                "title": title.strip(),
                "description": body.strip(),
                "step_by_step": "",
                "category": "Panduan Proposal dan Skripsi FTMM 2025",
                "subchapter": "",
                "source_name": PANDUAN_SKRIPSI_2025_URL,
                "source_url": PANDUAN_SKRIPSI_2025_URL,
            }
        )
    return entries


def distill(chunks_path: Path = EVAL_CHUNKS, buku_txt_path: Path = EVAL_BUKU_TXT) -> list[dict]:
    rows = [json.loads(line) for line in chunks_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    entries: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        if row.get("dipakai_kb") is not True:
            continue
        kategori = row.get("kategori", "")
        judul = row.get("judul", "")
        if kategori in ALLOWED_KATEGORI:
            topic = kategori
        elif kategori == "dokumen_resmi" and judul == "Panduan Pendidikan FTMM UNAIR 2024/2025":
            topic = "dokumen_ftmm"
        else:
            continue
        chunk_id = row.get("chunk_id", "")
        if not chunk_id or chunk_id in seen:
            continue
        seen.add(chunk_id)
        teks = row.get("teks", "").strip()
        if topic == "profil_staf":
            teks = strip_phones(teks)
        entries.append(
            {
                "id": chunk_id,
                "topic": topic,
                "title": judul,
                "description": teks,
                "step_by_step": "",
                "category": kategori,
                "subchapter": "",
                "source_name": row.get("url", "") or judul,
                "source_url": row.get("url", ""),
            }
        )
    entries.extend(parse_wisuda(buku_txt_path.read_text(encoding="utf-8", errors="ignore")))
    entries.extend(parse_panduan_skripsi_2025(PANDUAN_SKRIPSI_2025_TXT.read_text(encoding="utf-8", errors="ignore")))
    return entries


def main() -> None:
    entries = distill()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    counts = Counter(e["topic"] for e in entries)
    print(f"Wrote {len(entries)} entries to {OUTPUT}")
    for topic, count in sorted(counts.items()):
        print(f"  {topic}: {count}")


if __name__ == "__main__":
    main()
