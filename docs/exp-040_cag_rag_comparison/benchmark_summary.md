# Laporan Evaluasi Holistik Pure CAG vs Pure RAG pada Master Ground Truth

- **Tanggal:** 2026-12-01
- **Korpus Evaluasi:** `data/ground_truth/gt_master.json` (449 QA kueri terpadu)
- **Model Generator:** `deepseek-v4.1-flash` (backend `opencode`)
- **Model Embedding:** `nomic-embed-text-v2-moe` (768d MRL Native BLAS)
- **Hardware Environment:** NVIDIA GeForce RTX 5050 Laptop GPU (8GB VRAM) / Linux WSL2

---

## 1. Ringkasan Kinerja Multi-Tier Pipeline

| Komponen Pipeline | Metrik Utama | Nilai Capaian | Target Standar | Status |
|---|---|---|---|---|
| **Tier 2 Semantic Gate** | False Refusal Rate (FRR) | **1.34%** | $\le 3.00\%$ | PASS |
| **System-1 Decider (Jev)** | Routing Accuracy | **98.89%** | $\ge 95.00\%$ | PASS |
| **System-1 Decider (Jev)** | Latensi Routing P50 | **613.05 ms** | $< 1500\text{ ms}$ | PASS |
| **Course Retriever (369 MK)** | Hit@1 / Hit@3 | **95.7% / 99.7%** | $\ge 75\% / 88\%$ | PASS |
| **Course Retriever (Rank)** | MRR / NDCG@5 | **0.9765 / 0.9819** | $\ge 0.82 / 0.83$ | PASS |
| **Retriever Latency** | FAISS Search P50 | **168.24 ms** | $< 250.0\text{ ms}$ | PASS |

---

## 2. Komparasi Arsitektur

| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Latensi P95 (ms) | Tokens / Turn |
|---|---|---|---|---|---|
| **Pure CAG** | **70.88%** | **0.6823** | 4092.6 ms | 5625.7 ms | 340.0 |
| **Pure RAG** | **81.60%** | **0.8377** | 3358.8 ms | 4651.8 ms | 256.8 |

- Jalur eksekusi: **0** giliran dijawab tool deterministik (0 token); **898** giliran memakai generator.

---

## 3. Invarian Hardware

- **Peak VRAM Terpakai:** `795.0 MiB`
- **WSL2 Swap Used:** `8.1 MiB`
- **Mode Runtime:** generator hosted `opencode`; embedding lokal `nomic-embed-text-v2-moe`; tidak ada generator lokal yang dimuat.

---

## 4. Kesimpulan

1. **Komparasi arsitektur murni:** Pure CAG vs Pure RAG diukur pada korpus dan generator yang sama; tidak ada rute Hybrid.
2. **Beban generasi:** seluruh 898 giliran memakai generator; tidak ada jalur tool deterministik.
3. **FRR terkendali:** 1.34% di bawah ambang 3%; bukan nol, tetapi tidak menolak kueri akademik legal secara masif.
4. **Beban hardware:** generator hosted memindahkan VRAM generator; peak VRAM terukur 795.0 MiB.
5. **Trade-off murni:** Pure RAG fact recall 81.60% vs Pure CAG 70.88%; RAG unggul pada recall dan semantic similarity, CAG tanpa retrieval tetap lebih lambat pada korpus ini.

> Catatan: fact recall mengukur kelengkapan konten jawaban; kualitas sintaksis model bukan klaim riset.
