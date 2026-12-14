# Evaluasi Holistik Hybrid RAG-CAG pada Master Ground Truth

## Konteks Eksperimen
Revalidasi end-to-end penuh (449 QA) setelah gate routing Exp-045. Dibandingkan dengan Exp-039 pada konfigurasi yang sama: routing 99.78% vs 98.44%, FRR 0.00% vs 1.34%, fact recall 59.04% vs 58.44%, semantic 0.6349 vs 0.6312, Hit@3 99.73% identik. Trace mentah per kueri tersedia di `benchmark_raw_traces.jsonl`.

## Ringkasan Eksperimen
Evaluasi end-to-end 449 QA kueri `data/ground_truth/gt_master.json` dengan router Jev 1.14, generator hosted `deepseek-v4.1-flash` (backend `opencode`), dan embedding lokal `nomic-embed-text-v2-moe`.

---
## Konfigurasi Model & Runtime
- **Generator**: `deepseek-v4.1-flash` (snapshot 1017) via backend `opencode`; reasoning dimatikan.
- **Embedding**: `nomic-embed-text-v2-moe` (768d) via Ollama.
- **Router**: Jev 1.14; centroid hanya fallback.
- **Tool execution**: deterministik berdasarkan label rute.

- **Hybrid RAG-CAG**: rute Jev; tool deterministik untuk kurikulum, CAG/RAG untuk regulasi.
---
## Ringkasan Temuan Empiris
### 1. Kinerja Lapisan Pengarah & Temu Balik Informasi
- **Tier 2 Semantic Gate FRR**: **0.00%**
- **System-1 Decider Routing Accuracy**: **99.78%** (P50: **505.10 ms**)
- **Dense Course Retrieval (369 MK)**: Hit@1 **95.7%**, Hit@3 **99.7%**, Hit@5 **99.7%**, MRR **0.9765**, NDCG@5 **0.9819**

### 2. Arsitektur yang Diuji
| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Tokens / Turn |
|---|---|---|---|---|
| **Hybrid RAG-CAG** | **59.04%** | **0.6349** | 220.7 ms | 41.7 |

- Jalur eksekusi: **369** giliran tool deterministik (0 token); **80** giliran generator.

---
## Artefak
- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`.
- Skrip: `scripts/evaluate_holistic_gt_master.py`.
- Uji: `tests/test_holistic_gt_master.py`.
