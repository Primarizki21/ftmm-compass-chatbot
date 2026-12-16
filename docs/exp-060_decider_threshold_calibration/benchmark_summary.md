# Exp-060 - Kalibrasi Ambang Decider Centroid dan Probe Reroute

## Hipotesis

Ambang ambiguity guard centroid (`min_confidence`, `margin_threshold`, `score_cap`) dan probe reroute (`probe_score_min`) dapat dipilih ulang lewat 5-fold stratified CV pada data berlabel rute tanpa menurunkan akurasi rute.

## Setup

- 534 kueri unik berlabel 6 kelas dari trace evaluasi router (449 GT_MASTER + 60 probe awal + 32 SOP prototipe); deduplikasi teks kueri.
- Embedding lokal `nomic-embed-text-v2-moe`; skor memakai `data/decider_centroids.npz` (centroid + exemplar per kelas) yang beku.
- Decider grid: min_confidence 0.20-0.45 (step 0.01), margin_threshold 0.00-0.03 (step 0.005), score_cap 0.45-0.80 (step 0.05); 5-fold stratified CV seed 42; objektif mean balanced accuracy, tie-break ke titik produksi.
- Probe reroute: diterapkan saat rute Jev `CHAT_ONLY`/`SKS_CALCULATION` dan top-1 regulasi bertopik `profil_staf`/`program_studi`; grid skor 0.30-0.80.

## Ambang

| Parameter | Produksi | Terpilih |
|---|---:|---:|
| min_confidence | 0.35 | 0.32 |
| margin_threshold | 0.012 | 0.0 |
| score_cap | 0.6 | 0.6 |
| probe_score_min | 0.55 | 0.55 |

## Metrik Decider (semua 534 kueri)

| Set | Accuracy | Balanced Acc | Fallback rate |
|---|---:|---:|---:|
| Produksi | 80.15% | 89.76% | 9.93% |
| Terpilih | 86.14% | 91.71% | 0.0% |

CV balanced accuracy validasi: terpilih 87.15%-94.66% vs produksi 84.14%-92.34%.
Probe reroute: baseline 93.26% accuracy (0 trigger), terpilih 93.26% (0 trigger, ids []).

## Batas

Centroid dan exemplar tidak diluatih ulang; probe hanya punya sedikit kueri `profil_staf`/`program_studi` di luar koleksi evaluasi (terutama rute Jev), sehingga ambang probe ditopang oleh kasus yang memicu aturan, bukan distribusi luas.
