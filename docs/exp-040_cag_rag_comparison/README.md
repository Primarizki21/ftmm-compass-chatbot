# Evaluasi Holistik Pure CAG vs Pure RAG pada Master Ground Truth

## Ringkasan Eksperimen
Evaluasi end-to-end 449 QA kueri `data/ground_truth/gt_master.json` dengan router Jev 1.14, generator hosted `deepseek-v4.1-flash` (backend `opencode`), dan embedding lokal `nomic-embed-text-v2-moe`.

---
## Konfigurasi Model & Runtime
- **Generator**: `deepseek-v4.1-flash` (snapshot 1017) via backend `opencode`; reasoning dimatikan.
- **Embedding**: `nomic-embed-text-v2-moe` (768d) via Ollama.
- **Router**: Jev 1.14; centroid hanya fallback.
- **Tool execution**: tidak ada; seluruh jawaban dihasilkan generator.

- **Pure CAG**: system prompt statis (regulasi, 8 SOP, profil prodi); 0 ms retrieval.
- **Pure RAG**: FAISS dense retrieval top-3 setiap turn.
---
## Ringkasan Temuan Empiris
### 1. Kinerja Lapisan Pengarah & Temu Balik Informasi
- **Tier 2 Semantic Gate FRR**: **1.34%**
- **System-1 Decider Routing Accuracy**: **98.89%** (P50: **613.05 ms**)
- **Dense Course Retrieval (369 MK)**: Hit@1 **95.7%**, Hit@3 **99.7%**, Hit@5 **99.7%**, MRR **0.9765**, NDCG@5 **0.9819**

### 2. Arsitektur yang Diuji
| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Tokens / Turn |
|---|---|---|---|---|
| **Pure CAG** | **70.88%** | **0.6823** | 4092.6 ms | 340.0 |
| **Pure RAG** | **81.60%** | **0.8377** | 3358.8 ms | 256.8 |

- Jalur eksekusi: **0** giliran tool deterministik (0 token); **898** giliran generator.

---
## Artefak
- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`.
- Skrip: `scripts/evaluate_holistic_gt_master.py`.
- Uji: `tests/test_holistic_gt_master.py`.
