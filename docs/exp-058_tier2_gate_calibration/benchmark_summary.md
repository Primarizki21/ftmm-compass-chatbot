# Exp-058 - Kalibrasi Ambang Tier 2 Hybrid Gate

## Hipotesis

Ambang keputusan Tier 2 (academic_min, margin, adv_ood, adv_ac, task_min) dapat dipilih ulang lewat 5-fold cross-validation berstratifikasi dan tetap kompetitif pada fold validasi.

## Setup

- 778 kueri unik berlabel dari GT_MASTER (449), intent disambiguation (120), adversarial red-team subset OOS/benign (80), adversarial eval subset (50), router probe 534 kueri 6-kelas, dan 11 skenario internal Notion; deduplikasi teks kueri.
- Embedding lokal `nomic-embed-text-v2-moe` (768d) dihitung sekali per kueri; skor memakai cache anchor v7 dan hyperplane task yang beku.
- 5-fold stratified CV (seed 42); setiap fold menjadi data validasi sekali.
- Grid 5 dimensi (4375 kombinasi); kandidat wajib tidak menaikkan jumlah false refusal pada setiap grup in-scope dibanding produksi di setiap fold (termasuk GT_MASTER, benign control, curriculum inquiry, evaluasi benign, router probe, dan skenario personal Notion), lalu dipilih mean balanced accuracy validasi tertinggi; tie-break ke titik terdekat produksi.
- Audit anchor: leave-one-anchor-out terhadap keputusan pada threshold terpilih.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
| academic_min | 0.35 | 0.25 |
| margin | 0.02 | 0.01 |
| adv_ood | 0.55 | 0.55 |
| adv_ac | 0.22 | 0.15 |
| task_min | 0.1 | 0.1 |

## Metrik

| Set | Split | Balanced Acc | TPR (blokir OOD) | FRR |
|---|---|---:|---:|---:|
| production | all | 96.25% | 93.69% | 1.2% |
| selected | all | 96.47% | 93.69% | 0.75% |

CV balanced accuracy validasi per fold: terpilih 93.18%-100.00% (mean 96.47%) vs produksi 92.80%-100.00% (mean 96.24%). Jumlah maksimum keputusan berubah karena menghapus satu anchor: 4 dari 778 kueri.

## Batas

Hyperplane task dan daftar anchor tidak dilatih ulang; hanya threshold yang dipilih ulang. Dataset validasi berasal dari koleksi yang sama dengan eksperimen sebelumnya, sehingga hasil mengukur stabilitas ambang, bukan transfer ke korpus baru.
