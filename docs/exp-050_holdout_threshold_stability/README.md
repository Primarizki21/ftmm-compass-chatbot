# Exp-050 - Stabilitas Ambang Holdout

## Hipotesis

Ambang retrieval fallback (0.55 / 0.38 / 0.03) yang dikalibrasi pada 449 item tetap kompetitif ketika dipilih ulang tanpa stratum yang diuji.

## Setup

- 449 item GT_MASTER; skor course/regulation dari FAISS indices memakai satu embedding per kueri.
- 5 lipatan leave-one-programme-out pada 369 item silabus.
- 20 split stratifikasi 40/40 pada 80 item regulasi/SOP (seed 42).
- Grid: course_min 0.45-0.65, reg_min 0.30-0.45, margin 0.00-0.05 (step 0.01).
- Kalibrasi memilih akurasi tertinggi; tie-break ke titik terdekat dengan ambang produksi.

## Artefak

- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`

## Batas

Hanya ambang fallback yang dapat dipilih ulang. Anchor Tier 2 ditulis tangan dan Jev adalah layanan tertutup, sehingga kebocoran tuning keduanya tidak diukur oleh eksperimen ini.
