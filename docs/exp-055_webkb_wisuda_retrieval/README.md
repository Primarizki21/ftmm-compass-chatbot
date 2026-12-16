# exp-055 — Web KB + Wisuda Retrieval Mini-eval

Indeks regulasi diperluas dari 262 pasal (5 berkas Sheets) menjadi 797 butir: +531 chunk web FTMM terfilter dari repo eval (kategori akademik/regulasi/faq/program_studi/profil_fakultas/kemahasiswaan/fasilitas/mutu/penelitian/pengabdian/kerjasama/sdgs/profil_staf + 127 chunk Panduan Pendidikan FTMM 2024/2025) dan +4 subseksi BAB XVIII Yudisium dan Wisuda Buku Pedoman Pendidikan UNAIR 2024/2025 (18.1–18.4). Nomor telepon dibuang dari chunk profil staf; email dipertahankan. Berita, prestasi, dan agenda tidak diimpor.

## Cara reproduksi

```bash
uv run python scripts/distill_web_kb.py
uv run --env-file .env python scripts/ingest_regulations_faiss.py
uv run --env-file .env python scripts/evaluate_webkb_wisuda_exp055.py
```

Distilasi membaca korpus eval di `/home/primarizki/project/FTMM_Compass_chatbot_eval/web_kb_categorized/chunks.jsonl` dan teks Buku Pedoman di `web_kb/pdf/buku-pedoman-2024-2025.txt` repo yang sama. Indeks lama dibackup otomatis ke `data/faiss/backup_pre055/` pada ingest pertama.

## Hasil

| Arm | Dataset | n | Hit@3 | Hit@5 |
|---|---|---|---|---|
| new | web_gold | 70 | 78.57% | 81.43% |
| new | wisuda | 10 | 90.00% | 90.00% |
| new | gt_regulasi | 62 | 82.26% | 82.26% |
| baseline | web_gold | 70 | 0.00% | 0.00% |
| baseline | wisuda | 10 | 10.00% | 10.00% |
| baseline | gt_regulasi | 62 | 80.65% | 80.65% |

Baseline web_gold 0% bersifat struktural (chunk web tidak ada di indeks lama), bukan perbandingan metode. Metrik yang bermakna adalah wisuda 10% → 90% dan gt_regulasi yang tidak turun (80.65% → 82.26%) setelah korpus diperluas.

Batas: GT wisuda (`data/ground_truth/gt_wisuda.json`) adalah berkas lokal yang belum disinkronkan ke Google Sheet GT_MASTER; kueri W02 (frekuensi minimum rapat yudisium) meleset di top-5 karena chunk yudisium lama mengungguli subseksi 18.1.
