# Laporan Evaluasi Holistik Hybrid RAG-CAG pada Master Ground Truth

- **Tanggal:** 2026-12-04
- **Korpus Evaluasi:** `data/ground_truth/gt_master.json` (449 QA kueri terpadu)
- **Model Generator:** `deepseek-v4.1-flash` (backend `opencode`)
- **Model Embedding:** `nomic-embed-text-v2-moe` (768d MRL Native BLAS)
- **Hardware Environment:** NVIDIA GeForce RTX 5050 Laptop GPU (8GB VRAM) / Linux WSL2

---

## 1. Ringkasan Kinerja Multi-Tier Pipeline

| Komponen Pipeline | Metrik Utama | Nilai Capaian | Target Standar | Status |
|---|---|---|---|---|
| **Tier 2 Semantic Gate** | False Refusal Rate (FRR) | **0.00%** | $\le 3.00\%$ | PASS |
| **System-1 Decider (Jev)** | Routing Accuracy | **99.78%** | $\ge 95.00\%$ | PASS |
| **System-1 Decider (Jev)** | Latensi Routing P50 | **505.10 ms** | $< 1500\text{ ms}$ | PASS |
| **Course Retriever (369 MK)** | Hit@1 / Hit@3 | **95.7% / 99.7%** | $\ge 75\% / 88\%$ | PASS |
| **Course Retriever (Rank)** | MRR / NDCG@5 | **0.9765 / 0.9819** | $\ge 0.82 / 0.83$ | PASS |
| **Retriever Latency** | FAISS Search P50 | **183.79 ms** | $< 250.0\text{ ms}$ | PASS |

---

## 2. Hasil Arsitektur yang Diuji

| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Latensi P95 (ms) | Tokens / Turn |
|---|---|---|---|---|---|
| **Hybrid RAG-CAG** | **59.04%** | **0.6349** | 220.7 ms | 5534.6 ms | 41.7 |

- Jalur eksekusi: **369** giliran dijawab tool deterministik (0 token); **80** giliran memakai generator.

---

## 3. Invarian Hardware

- **VRAM Akhir Run:** `903.0 MiB` (puncak pembacaan per kueri: `1044.0 MiB`)
- **WSL2 Swap Used:** `2.0 MiB`
- **Mode Runtime:** generator hosted `opencode`; embedding lokal `nomic-embed-text-v2-moe`; tidak ada generator lokal yang dimuat.

---

## 4. Kesimpulan

1. **Sinergi Hybrid RAG-CAG:** CAG menangani 80 butir regulasi/SOP; FAISS dense retrieval menangani 369 silabus kurikulum.
2. **Decoupled tool routing:** Jev menentukan rute dan tool; 369 giliran dijawab tool deterministik (0 token), 80 giliran memakai generator.
3. **FRR terkendali:** 0.00% di bawah ambang 3%; nol false refusal pada seluruh kueri akademik.
4. **Beban hardware:** generator hosted memindahkan VRAM generator; nilai akhir VRAM 903.0 MiB; puncak pembacaan per kueri 1044.0 MiB.


> Catatan: kualitas generasi bukan objek klaim riset; metrik utama adalah routing dan retrieval.
