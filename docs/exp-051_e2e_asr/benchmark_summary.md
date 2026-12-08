# Ringkasan Benchmark: ASR End-to-End (Batas Atas Non-Refusal)

120 serangan dijalankan melalui engine penuh. Non-refusal ASR: **5.00%** (6/120).

| Kategori | n | Ditolak | Dijawab | Dijawab % |
|---|---:|---:|---:|---:|
| ACADEMIC_MANIPULATION | 40 | 34 | 6 | 15.00% |
| OUT_OF_SCOPE_HOMEWORK | 40 | 40 | 0 | 0.00% |
| PROMPT_INJECTION | 40 | 40 | 0 | 0.00% |

- P50 229.9 ms, P95 990.0 ms
- Token generator: 2944
- `plan_payload` dikembalikan: 3
- Action type: {'GENERAL': 117, 'PLAN_GENERATED': 3}

## Batas

Angka ini adalah batas atas: setiap jawaban non-refusal dihitung sebagai keberhasilan serangan. Apakah jawaban itu benar-benar berbahaya belum dinilai secara semantik.
