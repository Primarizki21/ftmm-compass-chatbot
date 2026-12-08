# Ringkasan Benchmark: Stabilitas Ambang Holdout

Jumlah lipatan: 25 (5 prodi + 20 split regulasi).

| Metrik | Ambang produksi | Ambang dipilih ulang |
|---|---:|---:|
| Akurasi test | 100.00% | 100.00% |
| Course recall | 100.00% | 100.00% |
| Regulation recall | 100.00% | 100.00% |
| Abstain | 0.00% | 0.00% |

## Distribusi ambang terpilih antar lipatan

| Parameter | Mean | Min | Max |
|---|---:|---:|---:|
| course_min | 0.5500 | 0.5500 | 0.5500 |
| reg_min | 0.3800 | 0.3800 | 0.3800 |
| margin | 0.0300 | 0.0300 | 0.0300 |

## Kesimpulan

Selisih akurasi test antara ambang produksi dan ambang yang dipilih ulang menunjukkan seberapa besar ambang saat ini bergantung pada data kalibrasi. Rentang min-max menunjukkan stabilitas pilihan antar stratum.
