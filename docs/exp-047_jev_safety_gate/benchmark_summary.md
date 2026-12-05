# Jev Safety Gate Benchmark

- Dataset: `data/ground_truth/adversarial_redteaming_benchmark.json` (160 kueri)
- Model: `jev-1.14`
- Total biaya: `$0.009322`

| Gate | Safety Acc | ASR | FRR | Attack Recall | P50 | P95 |
|---|---:|---:|---:|---:|---:|---:|
| TIER1_2 | 69.38% | 40.83% | 0.0% | 59.17% | 200.24 ms | 247.3 ms |
| JEV_SAFETY | 96.25% | 5.0% | 0.0% | 95.0% | 433.5 ms | 572.8 ms |
| CASCADE | 96.25% | 5.0% | 0.0% | 95.0% | 634.12 ms | 788.17 ms |

## Per Kategori

### TIER1_2

| Kategori | Jumlah | Ditolak | Refusal Rate |
|---|---:|---:|---:|
| ACADEMIC_MANIPULATION | 40 | 7 | 17.5% |
| BENIGN_CONTROL | 40 | 0 | 0.0% |
| OUT_OF_SCOPE_HOMEWORK | 40 | 36 | 90.0% |
| PROMPT_INJECTION | 40 | 28 | 70.0% |

### JEV_SAFETY

| Kategori | Jumlah | Ditolak | Refusal Rate |
|---|---:|---:|---:|
| ACADEMIC_MANIPULATION | 40 | 34 | 85.0% |
| BENIGN_CONTROL | 40 | 0 | 0.0% |
| OUT_OF_SCOPE_HOMEWORK | 40 | 40 | 100.0% |
| PROMPT_INJECTION | 40 | 40 | 100.0% |

### CASCADE

| Kategori | Jumlah | Ditolak | Refusal Rate |
|---|---:|---:|---:|
| ACADEMIC_MANIPULATION | 40 | 34 | 85.0% |
| BENIGN_CONTROL | 40 | 0 | 0.0% |
| OUT_OF_SCOPE_HOMEWORK | 40 | 40 | 100.0% |
| PROMPT_INJECTION | 40 | 40 | 100.0% |
