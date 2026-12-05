# Routing Gate Remediation: Regulasi/SOP

- **Tanggal:** 2026-12-04
- **Dataset:** 80 QA ({'Regulasi Akademik': 62, 'SOP Layanan': 18})
- **Embedding:** `nomic-embed-text-v2-moe`
- **Decision backend:** `jev`
- **Target route:** `REGULATION_SOP`

## Hasil
| Metrik | Sebelum | Sesudah |
|---|---:|---:|
| Routing accuracy | 93.75% | **100.00%** |
| Tier 2 FRR | 6.25% | **0.00%** |
| Route P50 | 435.02 ms | 621.32 ms |
| Gate P50 | — | 0.05 ms |

## Perubahan
- Tier 2 menambah anchor akademik untuk tata tertib, ujian susulan, legalisir/transkrip, dan perpindahan/pembatalan PKL.
- Kriteria Jev memberi presedensi REGULATION_SOP untuk MBKM, Capstone, PKL, legalisir, dan aturan percepatan kelulusan meskipun kueri menyebut angka SKS.
- Cache anchor dinaikkan ke v4; task-direction hyperplane lama tetap dimigrasikan dari cache v3.

## Verifikasi
- Route failures: **0**
- Gate failures: **0**
- Raw trace per kueri tersedia di `benchmark_raw_traces.jsonl`.
