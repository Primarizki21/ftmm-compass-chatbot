# Jev 1.14 Router Benchmark

Evaluasi live router Jev pada set berlabel; centroid tidak diukur sebagai pembanding.

## Ringkasan

| Dataset | n | Accuracy | Macro F1 | P50 (ms) | P95 (ms) | Fallback | Biaya (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 kelas | 92 | 0.9674 | 0.9782 | 486.79 | 1244.41 | 0.0109 | 0.002182 |
| GT_MASTER 2 kelas | 449 | 0.9265 | 0.9588 | 471.29 | 1277.53 | 0.0000 | 0.011281 |

## Per Kelas (6 kelas)

| Kelas | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| CHAT_ONLY | 12 | 1.0000 | 1.0000 | 1.0000 |
| PREREQUISITE | 12 | 1.0000 | 1.0000 | 1.0000 |
| SKS_CALCULATION | 12 | 0.9167 | 0.9167 | 0.9167 |
| DEGREE_PLANNING | 12 | 1.0000 | 1.0000 | 1.0000 |
| COURSE_DISCOVERY | 12 | 1.0000 | 1.0000 | 1.0000 |
| REGULATION_SOP | 32 | 0.9677 | 0.9375 | 0.9524 |

## Confusion Matrix (6 kelas)

| Expected \ Predicted | CHAT_ONLY | PREREQUISITE | SKS_CALCULATION | DEGREE_PLANNING | COURSE_DISCOVERY | REGULATION_SOP | FALLBACK_ALL | ERROR |
|---|---|---|---|---|---|---|---|---|
| CHAT_ONLY | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PREREQUISITE | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| SKS_CALCULATION | 0 | 0 | 11 | 0 | 0 | 1 | 0 | 0 |
| DEGREE_PLANNING | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| COURSE_DISCOVERY | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 |
| REGULATION_SOP | 0 | 0 | 1 | 0 | 0 | 30 | 1 | 0 |

## Catatan

- Model: `jev-1.14` melalui endpoint OpenCode Go.
- Tidak ada fallback centroid yang aktif selama Jev sehat; `fallback_rate` mengukur kegagalan live.
- Biaya memakai `usage.opencode.list_cost` dari respons API.
