# Exp-057: Korpus Panduan Proposal dan Skripsi FTMM 2025

## Sumber resmi

- Halaman resmi: `https://ftmm.unair.ac.id/portal-informasi/skripsi/` (tautan "Panduan Proposal dan Skripsi FTMM").
- PDF: **PANDUAN PROPOSAL DAN SKRIPSI FTMM 2025.pdf**, 50 halaman, 3.445.540 bytes, `sha256 492ddab476e3...` (disimpan lokal tidak di-commit).
- Excerpt teks tracked: `panduan_proposal_skripsi_2025_excerpt.txt` (Bagian I: Ketentuan Umum s.d. Larangan & Sanksi).

## Perubahan KB

- 6 chunk baru di index regulasi (topik `skripsi`), hasil `scripts/distill_web_kb.py`:
  1. Ketentuan Umum dan Persyaratan Proposal/Skripsi
  2. Alur Pelaksanaan Skripsi dan Ketentuan Bimbingan (8 kali proposal / 12 kali sidang)
  3. 3.1 Pengajuan Seminar Proposal dan Sidang Skripsi (**paling cepat 10 minggu sejak seminar proposal**)
  4. 3.2 Pelaksanaan dan Keputusan Hasil
  5. 3.3 Setelah Seminar Proposal/Sidang (**revisi paling lambat 21 hari**)
  6. 4. Larangan dan Sanksi
- Indeks: **797 -> 803 chunk** (`nomic-embed-text-v2-moe`, 768d).
- Normalizer: `semhas` -> **Sidang Skripsi** (istilah resmi FTMM), dan kata domain `revisi` dilindungi dari Levenshtein (sebelumnya berubah menjadi `visi`).

## Metrik retrieval-only (top-3 aktual CAG)

| ID | Query | Hit@1 | Hit@3 | Top-1 |
|---|---|---|---:|---|
| Q1 | setelah sempro boleh langsung semhas? | 1 | 1 | 0,6321 `3.1 ... (10 Minggu)` |
| Q2 | berapa lama jeda sempro ke sidang skripsi? | 1 | 1 | 0,6207 `3.1 ... (10 Minggu)` |
| Q3 | minimal bimbingan untuk sidang skripsi berapa kali? | 1 | 1 | 0,6210 `Bimbingan Skripsi` |
| Q4 | kapan batas revisi proposal setelah seminar proposal? | 1 | 1 | `3.3 ... (21 Hari)` |
| Q5 | semhas itu apa | 1 | 1 | `Pengajuan Sidang` (0,5586) |

Agregat: **Hit@1 100% (5/5), Hit@3 100% (5/5)** (Q5 `semhas itu apa` dinormalisasi ke `Sidang Skripsi itu apa`).

## Jawaban engine untuk N2

Query `setelah sempro boleh langsung semhas?` (sesi baru, profil kosong):
routing **CAG**, 3 chunk retrieved, jawaban menyatakan **tidak bisa langsung**,
menyebut **jeda minimal 10 minggu sejak seminar proposal**, pelaksanaan
seminar/sidang paling cepat **1 minggu setelah pendaftaran**, dan revisi bila
keputusan Lanjut. Istilah "semhas" dijelaskan bukan istilah resmi — tahap
resminya **Sidang Skripsi**.

## Batasan

- Retrieval-only dievaluasi dengan keberadaan kata kunci pada top-k, bukan
  penilaian relevansi manusia.
- Jawaban akhir tetap digenerate model hosted yang nondeterministik.
- PDF mentah tidak masuk Git sesuai aturan repo; hanya excerpt teks dan URL
  sumber yang dilacak.

## Verifikasi

`uv run --env-file .env pytest tests/test_panduan_skripsi_2025.py tests/test_notion_internal_testing.py tests/test_webkb_wisuda_retrieval.py tests/test_normalizer.py -q` PASS.
