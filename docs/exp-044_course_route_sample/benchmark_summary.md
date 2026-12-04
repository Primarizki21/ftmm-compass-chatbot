# Course Route Sample: Silabus Wajib/Pilihan

- **Tanggal:** 2026-12-04
- **Dataset:** 100 QA (20 Silabus Pilihan + 80 Silabus Wajib)
- **Embedding:** `nomic-embed-text-v2-moe`
- **Decision backend:** `jev`
- **Expected route:** `COURSE_DISCOVERY` (tolerant: COURSE_DISCOVERY, DEGREE_PLANNING, PREREQUISITE)

## Hasil
| Metrik | Nilai |
|---|---:|
| Tolerant route accuracy | **100.00%** (100/100) |
| Strict `COURSE_DISCOVERY` | 100.00% (100/100) |
| Tier 2 FRR | **0.00%** |
| `SKS_CALCULATION` | **0** |
| `REGULATION_SOP` | **0** |
| `FALLBACK_ALL` | **0** |
| Route P50 / P95 | 566.71 / 767.63 ms |
| Gate P50 / P95 | 0.05 / 0.14 ms |
| Backend | {'jev': 100} |
| Retried queries | 0 |

## Per Prodi
| Prodi | n | Tolerant | Strict | FRR |
|---|---:|---:|---:|---:|
| S1 Rekayasa Nanoteknologi | 20 | 20/20 (100.00%) | 20/20 | 0.00% |
| Teknik Elektro | 20 | 20/20 (100.00%) | 20/20 | 0.00% |
| Teknik Industri | 20 | 20/20 (100.00%) | 20/20 | 0.00% |
| Teknik Robotika dan Kecerdasan Buatan | 20 | 20/20 (100.00%) | 20/20 | 0.00% |
| Teknologi Sains Data | 20 | 20/20 (100.00%) | 20/20 | 0.00% |

## Per Source
| Source | n | Tolerant | Strict | FRR |
|---|---:|---:|---:|---:|
| Silabus Wajib | 80 | 80/80 (100.00%) | 80/80 | 0.00% |
| Silabus Pilihan | 20 | 20/20 (100.00%) | 20/20 | 0.00% |

## Route Distribution
| Route | Count |
|---|---:|
| `COURSE_DISCOVERY` | 100 |

## Acceptance
- Tolerant accuracy >= 99%: **True**
- Zero `SKS_CALCULATION`: **True**
- Zero `REGULATION_SOP`: **True**
- Zero false refusal: **True**
- `FALLBACK_ALL` <= 1: **True**
- **Overall: True**

## Failures
- Strict failures: **0**
- Tolerant failures: **0**
- Tier 2 blocked: **0**
- Detail per kueri tersedia di `benchmark_raw_traces.jsonl`.
