# Exp-045: Full GT_MASTER Routing Gate

- **Tanggal:** 2026-12-16
- **Sampel:** 449 QA GT_MASTER (369 silabus + 80 regulasi/SOP)
- **Embedding:** `nomic-embed-text-v2-moe`
- **Mode:** routing-only; tanpa retrieval dan tanpa generasi jawaban.

## Ringkasan

| Metrik | Nilai |
|---|---:|
| Strict route accuracy | **446/449** (99.33%) |
| Tolerant route accuracy | **446/449** (99.33%) |
| Tier 2 false refusal | **0/449** (0.0%) |
| Regulasi/SOP -> `SKS_CALCULATION` | **0** |
| Regulasi/SOP route correct | **78/80** |
| Silabus strict `COURSE_DISCOVERY` | **368/369** |
| Route P50 / P95 | 564.43 / 904.81 ms |
| Gate P50 / P95 | 0.11 / 0.29 ms |
| Embedding P50 / P95 | 411.24 / 609.78 ms |
| Backend | {'jev': 448, 'retrieval': 1} |
| Retried queries | 0 |
| Biaya Jev | $0.031746 |

## Per Source Type

| Source | n | Strict | Tolerant | FRR |
|---|---:|---:|---:|---:|
| Regulasi Akademik | 62 | 61 | 61 | 0.0% |
| SOP Layanan | 18 | 17 | 17 | 0.0% |
| Silabus Pilihan | 72 | 72 | 72 | 0.0% |
| Silabus Wajib | 297 | 296 | 296 | 0.0% |

## Route Distribution

| Route | Count |
|---|---:|
| `COURSE_DISCOVERY` | 368 |
| `FALLBACK_ALL` | 2 |
| `REGULATION_SOP` | 79 |

## Acceptance

- Strict correct >= 447: **False**
- Zero regulasi/SOP -> `SKS_CALCULATION`: **True**
- FRR <= 1.34% (<= 6/449): **True**
- **Overall: False**

## Failures

- Strict failures: **3**
- Tolerant failures: **3**
- Tier 2 blocked: **0**
- Regulasi/SOP -> `SKS_CALCULATION`: **0**
- Detail per kueri tersedia di `benchmark_raw_traces.jsonl`.

## Failure Detail

| ID | Source | Question | Expected | Predicted | Confidence |
|---|---|---|---|---|---:|
| 224 | Silabus Wajib | Pak/Bu, kalau saya mau mengambil mata kuliah Praktik Kerja Lapangan / PKL (KLT301) di semester 7, berapa beban studinya, apakah ada prasyarat, dan apa capaian pembelajarannya? | `COURSE_DISCOVERY` | `REGULATION_SOP` | 0.62 |
| 416 | SOP Layanan | Bu, KTM saya hilang. Bagaimana cara mengurus surat pengantar pembuatan KTM baru? | `REGULATION_SOP` | `FALLBACK_ALL` | 0.8 |
| 433 | Regulasi Akademik | Bu, apakah boleh PKL hanya 15 hari kerja jika saya menggantinya dengan jam lembur atau kerja tambahan? | `REGULATION_SOP` | `FALLBACK_ALL` | 0.75 |

Residual failure ini adalah kueri silabus PKL yang memuat istilah SOP; tidak ada kueri regulasi/SOP yang salah rute dan tidak ada false refusal. Tidak dilakukan patch regex per kueri.
