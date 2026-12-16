# Exp-062 - Kalibrasi Threshold Memory, Gazetteer, dan Normalizer

## Hipotesis

Batas Bounded Damerau-Levenshtein normalizer, threshold gazetteer (prodi, prodi-fallback, course), dan threshold ellipsis dapat diganti berbasis 5-fold CV pada dataset berlabel tanpa menurunkan hasil.

## Setup

- Noise robustness: 60 kueri (20 typo, 20 slang, 20 STT) dari `noise_eval_dataset.json`; metrik gabungan 50% token-F1 terhadap `clean_query` + 50% akurasi entitas (course/prodi/semester); 9 kandidat konfigurasi Levenshtein.
- Embedding lokal `nomic-embed-text-v2-moe` untuk 60 kueri ternormalisasi; prodi 20 berlabel + 40 null; normalize_prodi fallback; course 37 kueri yang expected-nya ada di gazetteer atau null.
- Ellipsis: 25 giliran `multiturn_eval.json` (6 giliran butuh resolusi entitas vs lainnya).
- 5-fold CV seed 42; tie-break ke nilai produksi.

## Hasil

| Parameter | Produksi | Terpilih | CV validasi |
|---|---:|---:|---:|
| Normalizer config | min_len 5, short 1 / long 2, window 2, code 2 | {'candidate_window': 2, 'code_max_dist': 2, 'long_max_dist': 1, 'min_word_len': 5, 'short_max_dist': 1, 'short_word_len': 5} | 89.91% combined |
| match_prodi threshold | 0.55 | 0.34 | 93.32% accuracy |
| match_prodi intent margin | 0.02 | 0.04 | — |
| normalize_prodi threshold | 0.45 | 0.44 | 92.08% accuracy |
| match_course threshold | 0.72 | 0.55 | 72.05% accuracy |
| ellipsis threshold | 0.70 | 0.7 (dipertahankan) | label proksi tidak valid (akurasi 12.92%) |
| match_focus threshold | 0.60 | 0.60 | tidak ada data berlabel |

Prodi produksi: {'threshold': 0.55, 'margin': 0.02, 'accuracy_pct': 78.33, 'binary_balanced_accuracy_pct': 70.0}; terpilih: {'threshold': 0.34, 'margin': 0.04, 'accuracy_pct': 93.33, 'binary_balanced_accuracy_pct': 95.0}.
Course produksi: {'threshold': 0.72, 'exact_accuracy_pct': 45.95, 'binary_balanced_accuracy_pct': 49.56}; terpilih: {'threshold': 0.55, 'exact_accuracy_pct': 64.86, 'binary_balanced_accuracy_pct': 77.06}. N usable=37.
Ellipsis produksi: {'threshold': 0.7, 'accuracy_pct': 28.0, 'binary_balanced_accuracy_pct': 52.63}; terpilih: {'threshold': 0.7, 'accuracy_pct': 28.0, 'binary_balanced_accuracy_pct': 52.63}.

## Batas

Dataset noise berukuran kecil (60) dan label course tidak lengkap (37/60 usable). Threshold focus dipertahankan karena tidak ada data berlabel. Threshold ellipsis tidak dapat divalidasi: label proksi `expected_target_entity` tidak konsisten dengan istilah rujukan, dan suku `sims[0] > sims[1]` membuat ambang 0.70 hampir selalu nonaktif (tetap 0.70, ditandai belum tervalidasi).
