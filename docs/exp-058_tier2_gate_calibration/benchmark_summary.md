# Exp-058 - Kalibrasi Ambang Tier 2 Hybrid Gate

## Hipotesis

Ambang keputusan Tier 2 (academic_min, margin, adv_ood, adv_ac, task_min) dapat dipilih ulang lewat 5-fold cross-validation berstratifikasi dan tetap kompetitif pada fold validasi.

## Setup

- 676 kueri unik berlabel dari GT_MASTER (449), intent disambiguation (120), adversarial red-team subset OOS/benign (80), dan adversarial eval subset (50); deduplikasi teks kueri.
- Embedding lokal `nomic-embed-text-v2-moe` (768d) dihitung sekali per kueri; skor memakai cache anchor v7 dan hyperplane task yang beku.
- 5-fold stratified CV (seed 42); setiap fold menjadi data validasi sekali.
- Grid 5 dimensi (4375 kombinasi); kandidat wajib tidak menghasilkan false refusal pada grup akademik GT_MASTER dan benign control di setiap fold, lalu dipilih mean balanced accuracy validasi tertinggi; tie-break ke titik terdekat produksi.
- Audit anchor: leave-one-anchor-out terhadap keputusan pada threshold terpilih.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
| academic_min | 0.35 | 0.3 |
| margin | 0.02 | 0.03 |
| adv_ood | 0.55 | 0.55 |
| adv_ac | 0.22 | 0.2 |
| task_min | 0.1 | 0.05 |

## Metrik

| Set | Split | Balanced Acc | TPR (blokir OOD) | FRR |
|---|---|---:|---:|---:|
| production | all | 96.46% | 93.64% | 0.71% |
| selected | all | 98.46% | 97.27% | 0.35% |

CV balanced accuracy validasi per fold: terpilih 95.45%-100.00% (mean 98.46%) vs produksi 90.47%-99.12% (mean 96.47%). Jumlah maksimum keputusan berubah karena menghapus satu anchor: 3 dari 676 kueri.

## Batas

Hyperplane task dan daftar anchor tidak dilatih ulang; hanya threshold yang dipilih ulang. Dataset validasi berasal dari koleksi yang sama dengan eksperimen sebelumnya, sehingga hasil mengukur stabilitas ambang, bukan transfer ke korpus baru.
