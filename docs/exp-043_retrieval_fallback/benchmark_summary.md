# Routing Gate Retrieval Fallback: Regulasi/SOP

- **Tanggal:** 2026-12-04
- **Dataset:** 80 QA ({'Regulasi Akademik': 62, 'SOP Layanan': 18})
- **Embedding:** `nomic-embed-text-v2-moe`
- **Decision backend:** `retrieval fallback (forced)`
- **Target route:** `REGULATION_SOP`

## Hasil
| Metrik | Nilai |
|---|---:|
| Routing accuracy | **100.00%** |
| Tier 2 FRR | **0.00%** |
| Route P50 | 0.32 ms |
| Route P95 | 0.44 ms |
| Gate P50 | 0.05 ms |
| Backend | {'retrieval': 80} |

## Catatan
- Jev client sengaja dibuat gagal agar jalur retrieval fallback benar-benar dieksekusi.
- Trace mencatat `route_backend=retrieval` untuk setiap kueri.

## Verifikasi
- Route failures: **0**
- Gate failures: **0**
- Raw trace per kueri tersedia di `benchmark_raw_traces.jsonl`.
