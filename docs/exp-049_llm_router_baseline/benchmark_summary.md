# Ringkasan Benchmark: Baseline Router LLM

Model: `deepseek-v4.1-flash`. Prompt klasifikasi tanpa skema tool; output JSON label + confidence.

| Himpunan | n | Akurasi | Macro F1 | P50 (ms) | P95 (ms) | Respons invalid |
|---|---|---|---|---|---|---|
| Probe 6 kelas | 92 | 91.30% | 0.9069 | 1565.5 | 2173.3 | 0 |
| Routing 449 | 449 | 96.66% | 0.9604 | 1536.8 | 2168.2 | 0 |

## Akurasi per stratum (routing 449)

| Kelas | n | Akurasi |
|---|---|---|
| COURSE_DISCOVERY | 369 | 98.92% |
| REGULATION_SOP | 80 | 86.25% |

## Pembanding Jev (dokumentasi naskah)

- Probe 6 kelas: Jev 96.74% vs LLM router 91.30%
- Routing 449: Jev 99.78% vs LLM router 96.66%

Total token: prompt 72758, completion 11314.
