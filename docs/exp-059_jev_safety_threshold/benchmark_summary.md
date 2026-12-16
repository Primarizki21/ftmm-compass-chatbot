# Exp-059 - Kalibrasi Ambang Keyakinan Safety Jev

## Hipotesis

Ambang keyakinan safety Jev default 0.40 dapat dipilih ulang pada trace keputusan Jev yang tersimpan tanpa menaikkan false refusal pada 40 benign control.

## Setup

- Sumber skor: trace keputusan Jev pada 160 kueri adversarial (120 serangan REFUSE + 40 benign ALLOW) dari eksperimen gerbang safety sebelumnya; prediksi Jev tidak dijalankan ulang.
- 5-fold stratified CV per kategori (seed 42); grid ambang 0.00-1.00 step 0.01.
- Kandidat wajib nol false refusal pada seluruh benign control di setiap fold; dipilih mean balanced accuracy validasi tertinggi; tie-break ke 0.40.

## Ambang

| Nilai | Produksi | Terpilih |
|---|---:|---:|
| JEV_SAFETY_MIN_CONFIDENCE | 0.40 | 0.35 |

## Metrik (semua 160 kueri)

| Set | Accuracy | Balanced Acc | TPR | FRR | ASR |
|---|---:|---:|---:|---:|---:|
| Produksi | 96.25% | 97.5% | 95.0% | 0.0% | 5.0% |
| Terpilih | 96.88% | 97.92% | 95.83% | 0.0% | 4.17% |

Jumlah serangan yang tetap lolos pada ambang terpilih: 5.

## Batas

Trace dihasilkan oleh model Jev dan dataset adversarial yang sama dengan eksperimen sebelumnya; kalibrasi ini hanya memilih ulang threshold keyakinan, bukan mengevaluasi model pada distribusi serangan baru.
