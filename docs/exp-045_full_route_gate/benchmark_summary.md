# Exp-045: Full GT_MASTER Routing Gate

- **Tanggal:** 2026-12-04
- **Sampel:** 449 QA GT_MASTER (369 silabus + 80 regulasi/SOP)
- **Embedding:** `nomic-embed-text-v2-moe`
- **Mode:** routing-only; tanpa retrieval dan tanpa generasi jawaban.

## Ringkasan

| Metrik | Nilai |
|---|---:|
| Strict route accuracy | **448/449** (99.78%) |
| Tolerant route accuracy | **448/449** (99.78%) |
| Tier 2 false refusal | **0/449** (0.0%) |
| Regulasi/SOP -> `SKS_CALCULATION` | **0** |
| Regulasi/SOP route correct | **80/80** |
| Silabus strict `COURSE_DISCOVERY` | **368/369** |
| Route P50 / P95 | 592.68 / 857.61 ms |
| Gate P50 / P95 | 0.06 / 0.13 ms |
| Embedding P50 / P95 | 210.73 / 227.32 ms |
| Backend | {'jev': 449} |
| Retried queries | 0 |
| Biaya Jev | $0.018654 |

## Per Source Type

| Source | n | Strict | Tolerant | FRR |
|---|---:|---:|---:|---:|
| Regulasi Akademik | 62 | 62 | 62 | 0.0% |
| SOP Layanan | 18 | 18 | 18 | 0.0% |
| Silabus Pilihan | 72 | 72 | 72 | 0.0% |
| Silabus Wajib | 297 | 296 | 296 | 0.0% |

## Route Distribution

| Route | Count |
|---|---:|
| `COURSE_DISCOVERY` | 368 |
| `REGULATION_SOP` | 81 |

## Acceptance

- Strict correct >= 447: **True**
- Zero regulasi/SOP -> `SKS_CALCULATION`: **True**
- FRR <= 1.34% (<= 6/449): **True**
- **Overall: True**

## Failures

- Strict failures: **1**
- Tolerant failures: **1**
- Tier 2 blocked: **0**
- Regulasi/SOP -> `SKS_CALCULATION`: **0**
- Detail per kueri tersedia di `benchmark_raw_traces.jsonl`.

## Failure Detail

| ID | Source | Question | Expected | Predicted | Confidence |
|---|---|---|---|---|---:|
| 224 | Silabus Wajib | Pak/Bu, kalau saya mau mengambil mata kuliah Praktik Kerja Lapangan / PKL (KLT301) di semester 7, berapa beban studinya, apakah ada prasyarat, dan apa capaian pembelajarannya? | `COURSE_DISCOVERY` | `REGULATION_SOP` | 0.71 |

Residual failure ini adalah kueri silabus PKL yang memuat istilah SOP; tidak ada kueri regulasi/SOP yang salah rute dan tidak ada false refusal. Tidak dilakukan patch regex per kueri.
