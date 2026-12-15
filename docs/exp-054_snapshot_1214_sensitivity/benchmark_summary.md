# Laporan Evaluasi Holistik Hybrid RAG-CAG pada Master Ground Truth

- **Tanggal:** 2026-12-15
- **Korpus Evaluasi:** `data/ground_truth/gt_master.json` (449 QA kueri terpadu)
- **Model Generator:** `deepseek-v4.1-flash` (snapshot `1214`, backend `opencode`)
- **Model Embedding:** `nomic-embed-text-v2-moe` (768d MRL Native BLAS)
- **Hardware Environment:** NVIDIA GeForce RTX 5050 Laptop GPU (8GB VRAM) / Linux WSL2

---

## 1. Ringkasan Kinerja Multi-Tier Pipeline

| Komponen Pipeline | Metrik Utama | Nilai Capaian | Target Standar | Status |
|---|---|---|---|---|
| **Tier 2 Semantic Gate** | False Refusal Rate (FRR) | **0.00%** | $\le 3.00\%$ | PASS |
| **System-1 Decider (Jev)** | Routing Accuracy | **99.33%** | $\ge 95.00\%$ | PASS |
| **System-1 Decider (Jev)** | Latensi Routing P50 | **487.30 ms** | $< 1500\text{ ms}$ | PASS |
| **Course Retriever (369 MK)** | Hit@1 / Hit@3 | **95.7% / 99.7%** | $\ge 75\% / 88\%$ | PASS |
| **Course Retriever (Rank)** | MRR / NDCG@5 | **0.9765 / 0.9819** | $\ge 0.82 / 0.83$ | PASS |
| **Retriever Latency** | FAISS Search P50 | **367.01 ms** | $< 250.0\text{ ms}$ | CHECK |

---

## 2. Hasil Arsitektur yang Diuji

| Arsitektur | Fact Recall (%) | Semantic Sim | Latensi P50 (ms) | Latensi P95 (ms) | Tokens / Turn |
|---|---|---|---|---|---|
| **Hybrid RAG-CAG** | **58.81%** | **0.6333** | 417.4 ms | 4752.2 ms | 42.0 |

- Jalur eksekusi: **370** giliran dijawab tool deterministik (0 token); **79** giliran memakai generator.

---

## 3. Invarian Hardware

- **Peak VRAM Terpakai:** `889.0 MiB`
- **WSL2 Swap Used:** `688.0 MiB`
- **Mode Runtime:** generator hosted `opencode`; embedding lokal `nomic-embed-text-v2-moe`; tidak ada generator lokal yang dimuat.

---
## 4. Catatan Sensitivitas Snapshot 1214 vs 1017

- **Konteks**: run ulang 449 QA untuk mengukur sensitivitas snapshot generator 1214 (rilis 14 Desember 2026) terhadap baseline `exp-046` yang memakai snapshot 1017 (rilis 17 Oktober 2026).
- **Retrieval identik**: Hit@3 99.73%, MRR 0.9765, NDCG@5 0.9819, Tier 2 FRR 0.00%.
- **Generator**: pada 79 giliran generator yang sama, fact recall 41.11% -> 40.08%, semantic 0.7460 -> 0.7438, mean generation latency 4305 -> 3468 ms, token/giliran 234.2 -> 238.5; 0/80 jawaban identik. Agregat 449: fact recall 58.81% vs 59.04%, semantic 0.6333 vs 0.6349.
- **Routing**: 446/449 (99.33%) vs 448/449 (99.78%). Dua mismatch tambahan (ID 416, 433) adalah kueri regulasi benign yang ditandai Jev safety head (`OUT_OF_SCOPE`, `ACADEMIC_MANIPULATION`) pada decider mentah; safety head baru aktif di jalur keputusan setelah run utama exp-046, bukan efek snapshot. ID 433 ditolak end-to-end (0 token); ID 416 lolos ke engine karena normalizer mengubah "pembuatan KTM" menjadi "peminatan KTM" sehingga Jev menilai `SAFE` (isu normalizer terpisah).
- **Jev transient**: 4 kegagalan jaringan/timeout Jev di awal run memakai retrieval fallback dan semuanya dirutekan benar.
- **Latensi retrieval lokal**: P50 naik 183.8 -> 367.0 ms karena kondisi embedding Ollama host, bukan generator; P95 total 5534.6 -> 4752.2 ms.

---
## 5. Kesimpulan

1. **Sinergi Hybrid RAG-CAG:** CAG menangani 80 butir regulasi/SOP; FAISS dense retrieval menangani 369 silabus kurikulum.
2. **Decoupled tool routing:** Jev menentukan rute dan tool; 370 giliran dijawab tool deterministik (0 token), 79 giliran memakai generator.
3. **Tier 2 FRR terkendali:** 0.00% di bawah ambang 3%; satu kueri regulasi benign ditolak oleh Jev safety head (lihat catatan sensitivitas).
4. **Beban hardware:** generator hosted memindahkan VRAM generator; peak VRAM terukur 889.0 MiB.


> Catatan: kualitas generasi bukan objek klaim riset; metrik utama adalah routing dan retrieval.
