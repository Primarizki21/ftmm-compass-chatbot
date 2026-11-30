# Exp-033: Jev 1.14 Router Full Benchmark

- **Tanggal**: 30 November 2026
- **Hipotesis**: Jev 1.14 (System One, hosted) dapat menggantikan centroid sebagai router utama 6 kelas tanpa fallback pada kondisi normal.
- **Dataset**:
  - **6 kelas**: 60 kueri berlabel dari exp-011 (CHAT_ONLY, PREREQUISITE, SKS_CALCULATION, DEGREE_PLANNING, COURSE_DISCOVERY) + 32 prototipe REGULATION_SOP.
  - **GT_MASTER 2 kelas**: 449 kueri (369 COURSE_DISCOVERY, 80 REGULATION_SOP).
- **Setup**:
  - Model `jev-1.14` via `https://opencode.ai/inference/go/systemone/v1/systemone`.
  - Timeout 3.0 s; 4 worker paralel; centroid fallback hanya jika Jev gagal.
  - Biaya memakai `usage.opencode.list_cost` dari respons API.
- **Hasil**:

| Dataset | n | Accuracy | Macro F1 | P50 (ms) | P95 (ms) | Fallback | Biaya (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 kelas | 92 | 0.9674 | 0.9782 | 486.79 | 1244.41 | 0.0109 | 0.002182 |
| GT_MASTER 2 kelas | 449 | 0.9265 | 0.9588 | 471.29 | 1277.53 | 0.0000 | 0.011281 |

- **Temuan**:
  1. Jev unggul pada CHAT_ONLY, PREREQUISITE, dan DEGREE_PLANNING (F1 1.0000 pada set 6 kelas).
  2. Kesalahan utama pada set 6 kelas: 1 kueri SKS diprediksi REGULATION_SOP, dan 1 prototipe SOP diprediksi SKS.
  3. Pada GT_MASTER, seluruh kesalahan adalah COURSE_DISCOVERY yang diprediksi PREREQUISITE (recall 0.9295); presisi kedua kelas 1.0000.
  4. Satu timeout terjadi pada prototipe SOP; karena itu `JEV_TIMEOUT_SECONDS` dinaikkan dari 1.5 s ke 3.0 s.
  5. P95 latency ~1.28 s; jalur ini bukan pengganti latensi centroid (<0.1 ms), melainkan peningkatan kualitas routing.
- **Keputusan**:
  - Jev 1.14 menjadi router utama; centroid hanya fallback.
  - Tool dieksekusi deterministik berdasarkan label Jev; generator tidak menerima skema tool.
- **Artefak**:
  - `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`.
  - Skrip: `scripts/evaluate_jev_router.py`.
  - Uji: `tests/test_jev_router_eval.py`.
- **Reproduksi**:
  ```bash
  uv run --env-file .env python scripts/evaluate_jev_router.py
  ```
