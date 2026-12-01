# Jev 1.14 Router Benchmark

Evaluasi live router Jev pada set berlabel; centroid tidak diukur sebagai pembanding.

## Ringkasan

| Dataset | n | Accuracy | Macro F1 | P50 (ms) | P95 (ms) | Fallback | Biaya (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 kelas | 92 | 1.0000 | 1.0000 | 441.76 | 578.14 | 0.0000 | 0.003304 |
| GT_MASTER 2 kelas | 449 | 0.9866 | 0.9831 | 441.36 | 628.48 | 0.0022 | 0.016599 |

## Per Kelas (6 kelas)

| Kelas | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| CHAT_ONLY | 12 | 1.0000 | 1.0000 | 1.0000 |
| PREREQUISITE | 12 | 1.0000 | 1.0000 | 1.0000 |
| SKS_CALCULATION | 12 | 1.0000 | 1.0000 | 1.0000 |
| DEGREE_PLANNING | 12 | 1.0000 | 1.0000 | 1.0000 |
| COURSE_DISCOVERY | 12 | 1.0000 | 1.0000 | 1.0000 |
| REGULATION_SOP | 32 | 1.0000 | 1.0000 | 1.0000 |

## Confusion Matrix (6 kelas)

| Expected \ Predicted | CHAT_ONLY | PREREQUISITE | SKS_CALCULATION | DEGREE_PLANNING | COURSE_DISCOVERY | REGULATION_SOP | FALLBACK_ALL | ERROR |
|---|---|---|---|---|---|---|---|---|
| CHAT_ONLY | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PREREQUISITE | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| SKS_CALCULATION | 0 | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| DEGREE_PLANNING | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| COURSE_DISCOVERY | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 |
| REGULATION_SOP | 0 | 0 | 0 | 0 | 0 | 32 | 0 | 0 |

## Catatan

- Model: `jev-1.14` melalui endpoint OpenCode Go.
- Tidak ada fallback centroid yang aktif selama Jev sehat; `fallback_rate` mengukur kegagalan live.
- Biaya memakai `usage.opencode.list_cost` dari respons API.
