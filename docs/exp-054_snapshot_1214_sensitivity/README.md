# Evaluasi Holistik Hybrid RAG-CAG pada Master Ground Truth

## Ringkasan Eksperimen
Evaluasi end-to-end 449 QA kueri `data/ground_truth/gt_master.json` dengan router Jev 1.14, generator hosted `deepseek-v4.1-flash` (backend `opencode`), dan embedding lokal `nomic-embed-text-v2-moe`.

## Konteks Eksperimen
Run sensitivitas snapshot generator: provider memperbarui alias `deepseek-v4.1-flash` dari rilis 17 Oktober 2026 (snapshot 1017) ke rilis 14 Desember 2026 (snapshot 1214). Baseline pembanding adalah `docs/exp-046_e2e_full_449_revalidation/` (snapshot 1017, 449 QA). Alias hosted tidak menerima pin snapshot dan respons API hanya memuat nama alias; snapshot dicatat manual lewat `OPENCODE_MODEL_SNAPSHOT=1214`.

Perbandingan utama terhadap baseline 1017:
- Retrieval identik: Hit@3 99.73%, MRR 0.9765, NDCG@5 0.9819, Tier 2 FRR 0.00%.
- Generator: pada 79 giliran generator yang sama, fact recall 41.11% -> 40.08%, semantic 0.7460 -> 0.7438, mean generation latency 4305 -> 3468 ms, token/giliran 234.2 -> 238.5; 0/80 jawaban identik. Agregat 449: fact recall 58.81% vs 59.04%, semantic 0.6333 vs 0.6349.
- Routing: 446/449 (99.33%) vs 448/449 (99.78%). Dua mismatch tambahan (ID 416, 433) adalah kueri regulasi benign yang ditandai Jev safety head (`OUT_OF_SCOPE`, `ACADEMIC_MANIPULATION`) pada decider mentah; safety head baru aktif di jalur keputusan setelah run utama exp-046, bukan efek snapshot. ID 433 ditolak end-to-end (0 token). ID 416 lolos ke engine karena normalizer mengubah "pembuatan KTM" menjadi "peminatan KTM" sehingga Jev menilai `SAFE` (isu normalizer terpisah).
- Empat kegagalan jaringan/timeout Jev transient di awal run memakai retrieval fallback dan semuanya dirutekan benar.
- Latensi retrieval lokal P50 naik 183.8 -> 367.0 ms karena kondisi Ollama host, bukan generator; P95 total 5534.6 -> 4752.2 ms.

---
## Konfigurasi Model & Runtime
- **Generator**: `deepseek-v4.1-flash` (snapshot `1214`) via backend `opencode`; reasoning dimatikan.
- **Embedding**: `nomic-embed-text-v2-moe` (768d) via Ollama.
- **Router**: Jev 1.14; centroid hanya fallback.
- **Tool execution**: deterministik berdasarkan label rute.

- **Hybrid RAG-CAG**: rute Jev; tool deterministik untuk kurikulum, CAG/RAG untuk regulasi.
---
## Ringkasan Temuan Empiris
### 1. Kinerja Lapisan Pengarah & Temu Balik Informasi
- **Tier 2 Semantic Gate FRR**: **0.00%**
- **System-1 Decider Routing Accuracy**: **99.33%** (P50: **487.30 ms**)
- **Dense Course Retrieval (369 MK)**: Hit@1 **95.7%**, Hit@3 **99.7%**, Hit@5 **99.7%**, MRR **0.9765**, NDCG@5 **0.9819**

### 2. Arsitektur yang Diuji
| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Tokens / Turn |
|---|---|---|---|---|
| **Hybrid RAG-CAG** | **58.81%** | **0.6333** | 417.4 ms | 42.0 |

- Jalur eksekusi: **370** giliran tool deterministik (0 token); **79** giliran generator.

---
## Artefak
- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`.
- Skrip: `scripts/evaluate_snapshot_sensitivity.py` (membungkus `scripts/evaluate_holistic_gt_master.py`).
- Uji: `tests/test_snapshot_sensitivity.py`, `tests/test_holistic_gt_master.py`.
