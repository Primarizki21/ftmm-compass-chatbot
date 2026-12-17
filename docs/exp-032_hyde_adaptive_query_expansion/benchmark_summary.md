# Laporan Benchmarking Komparatif HyDE dan Adaptive Query Expansion (Exp-032)

- **Tanggal:** 2026-10-23
- **Generator:** `llama3.2:3b` (Local SLM 3B)
- **Embedding:** `nomic-embed-text-v2-moe` (768d MRL Native BLAS)
- **Hardware:** NVIDIA GeForce RTX 5050 Laptop GPU (8GB VRAM) / Linux WSL2
- **Total Kueri:** 80 kueri terstratifikasi (20 Lexical, 20 Slang, 20 Thematic, 20 Cross-Prodi)
- **Peak VRAM:** 3209 MiB (Invarian $\le 7.000\text{ MiB}$, Zero Swapping PASS)

---

## 1. Tabel Kinerja Komparatif 4 Varian Retrieval (Korpus 80 Kueri Penuh)

| Varian Retrieval | Hit@1 (%) | Hit@3 (%) | Hit@5 (%) | MRR | NDCG@5 | Pre-Retrieval (ms) | P50 Latency (ms) | HyDE Trigger (%) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Direct_Dense** | **62.50%** | **82.50%** | **90.00%** | **0.7335** | **0.7619** | 0.0 ms | **185.2 ms** | 0.0% |
| **BM25_Sparse** | **61.25%** | **80.00%** | **81.25%** | **0.7004** | **0.7103** | 0.0 ms | **1.3 ms** | 0.0% |
| **Blind_HyDE** | **57.50%** | **77.50%** | **83.75%** | **0.6796** | **0.7031** | 1246.5 ms | **1400.6 ms** | 100.0% |
| **Adaptive_HyDE** | **56.25%** | **78.75%** | **83.75%** | **0.6744** | **0.6991** | 864.2 ms | **1548.0 ms** | 71.2% |

---

## 2. Perincian Kinerja per Kategori Kueri (Hit@3 & Latensi P50)

| Kategori Kueri | Direct Dense (Hit@3 / P50) | BM25 Sparse (Hit@3 / P50) | Blind HyDE (Hit@3 / P50) | Adaptive HyDE (Hit@3 / P50) |
|---|:---:|:---:|:---:|:---:|
| **EXPLICIT_LEXICAL** | 100.0% / 181.4ms | 100.0% / 1.6ms | **100.0%** / 1397.1ms | **100.0%** / **368.5ms** |
| **SLANG_INFORMAL** | 75.0% / 187.4ms | 65.0% / 0.9ms | **75.0%** / 1386.2ms | **75.0%** / **1548.3ms** |
| **THEMATIC_ABSTRACT** | 70.0% / 185.0ms | 65.0% / 1.5ms | **65.0%** / 1371.6ms | **65.0%** / **1553.9ms** |
| **CROSS_DISCIPLINARY** | 85.0% / 186.7ms | 90.0% / 1.1ms | **70.0%** / 1419.0ms | **75.0%** / **1603.7ms** |

---

## 3. Temuan Kunci Riset & Implikasi Ilmiah (Bab 4 Laporan Tugas Akhir)

> Koreksi 17 Desember 2026: narasi lama menyebut "lonjakan signifikan" dan "keunggulan mutlak" yang tidak didukung CSV. Angka di bawah ini sesuai `benchmark_metrics.csv`.

1. **Direct_Dense mengungguli kedua varian HyDE pada semua metrik agregat (n=80):**
   - Direct_Dense Hit@3 82.50%, MRR 0.7335, NDCG@5 0.7619; Blind HyDE 77.50%/0.6796/0.7031; Adaptive HyDE 78.75%/0.6744/0.6991. BM25 80.00%.
2. **Tidak ada kategori yang menang dari HyDE:**
   - `SLANG_INFORMAL` seri 75% (Direct, Blind, Adaptive); `THEMATIC_ABSTRACT` Direct 70% vs HyDE 65%; `CROSS_DISCIPLINARY` Direct 85% vs Blind 70%/Adaptive 75%. `EXPLICIT_LEXICAL` 100% di semua varian, tetapi HyDE menambah latensi.
3. **Penalti latensi HyDE pada SLM 3B lokal:**
   - P50 latensi Direct_Dense 185.2 ms; Blind HyDE 1400.6 ms; Adaptive HyDE 1548.0 ms. Adaptive gate menurunkan latensi pada kueri eksplisit (368.5 ms) tetapi keseluruhan lebih lambat dari Blind karena biaya cabang yang terpicu.
4. **Zero WSL2 Swapping & VRAM Pinning Terverifikasi:**
   - Penerapan protokol *Decoupled Two-Stage Batch* menjaga Peak VRAM di bawah batas 7.000 MiB dengan zero disk thrashing pada virtual disk WSL2.

**Kesimpulan:** pada konfigurasi SLM lokal 3B ini HyDE bukan perbaikan retrieval; Direct_Dense dipilih untuk produksi dan `should_use_hyde` tidak memiliki call site produksi.
