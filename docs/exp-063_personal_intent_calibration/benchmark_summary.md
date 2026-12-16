# Exp-063 - Kalibrasi Ambang Router Personal

## Hipotesis

Threshold router personal (`threshold`, `contrast_margin`, `margin_threshold`) dapat dipilih ulang lewat 5-fold stratified CV pada dataset kueri personal vs non-personal tanpa false personal pada kueri non-personal.

## Setup

- Dataset berlabel buatan penulis: 120 kueri = 4 intent personal x 20 (sks_summary, weekly_schedule, polling_votes, active_plan) + 40 kueri akademik non-personal; ditrack di `docs/exp-063_personal_intent_calibration/personal_intent_benchmark.json`.
- Embedding lokal `nomic-embed-text-v2-moe`; prototipe personal (28) dan non-personal (15) dari kode; skor cosine top-1/kedua/contrast.
- Grid threshold 0.50-0.90 (step 0.01), contrast_margin 0.00-0.20 (step 0.01), margin_threshold 0.00-0.10 (step 0.01); kandidat wajib nol false personal di setiap fold; objektif mean balanced accuracy; tie-break ke titik produksi.
- Audit prototipe: leave-one-prototype-out terhadap keputusan terpilih.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
| threshold | 0.72 | 0.67 |
| contrast_margin | 0.08 | 0.06 |
| margin_threshold | 0.02 | 0.02 |

## Metrik (semua 120 kueri)

| Set | Accuracy | Balanced Acc | False personal |
|---|---:|---:|---:|
| Produksi | 84.17% | 81.0% | 0 (0.0%) |
| Terpilih | 95.83% | 95.0% | 0 (0.0%) |

CV balanced accuracy validasi per fold: terpilih 90.00%-100.00% vs produksi 75.00%-90.00%. Leave-one-prototype-out maksimum mengubah 8 dari 120 keputusan.

## Batas

Dataset adalah buatan penulis (parafrase, bukan log mahasiswa nyata); threshold dan prototipe bisa bias terhadap gaya penulisan pembuat; evaluasi ini mengukur konsistensi pemilihan threshold, bukan transfer ke distribusi nyata.
