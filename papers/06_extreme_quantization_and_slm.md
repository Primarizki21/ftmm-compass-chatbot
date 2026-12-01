# Pilar 6: Extreme Low-Resource Quantization & Small Language Models

Dokumen ini mendokumentasikan landasan ilmiah di balik pemilihan arsitektur model bahasa skala kecil (SLM) dan kuantisasi bobot ternary (1.58-bit) untuk komputasi lokal pada GPU laptop (NVIDIA RTX 5050 8GB VRAM).

---

## 1. Latar Belakang Masalah: Batasan Hardware Laptop & Zero Swapping Invariant
Penerapan sistem AI institusional pada hardware lokal menghadapi kendala ketat:
- VRAM GPU laptop terbatas (8 GB).
- RAM Host WSL2 terbatas (~7.4 GB).
- Menjalankan model FP16 7B membutuhkan VRAM $\ge 14\text{ GB}$ (tidak mungkin di laptop konsumen).
- Kuantisasi 4-bit standar (GGUF Q4_K_M) pada model 7B menyisakan sedikit ruang untuk KV cache dan model embedding, berisiko memicu memory paging / swapping ke virtual disk `.vhdx` yang menurunkan performa hingga 100x lipat.

---

## 2. Literatur Ilmiah Utama & Analisis Mendalam

### 2.1 "The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits" (Ma, Wang, et al., 2024)
- **Penulis**: Shuming Ma, Hongyu Wang, Lingxiao Ma, Lei Wang, Wang Shen, Saksham Chen, Jilong Xue, Furu Wei (Microsoft Research)
- **Publikasi**: *arXiv preprint*, arXiv:2402.17764 (2024) | Sitasi: 35
- **Temuan Kunci**:
  - Arsitektur BitNet b1.58 menetapkan setiap bobot dalam matriks transformer bernilai $\{-1, 0, +1\}$.
  - Menggantikan operasi perkalian matriks titik-mengambang ($FP16/FP32$) menjadi operasi penjumlahan integer murni (Int8 add), menghemat konsumsi energi hingga 71% dan memori grafis hingga 82%.
  - Kualitas pemodelan bahasa menyaingi model FP16 pada skala parameter yang sebanding.
- **Dampak pada FTMM COMPASS**:
  - Landasan ilmiah pengadopsian model Native Ternary **Bonsai 4B (PQ2_0)** pada `scripts/evaluate_ternary_bonsai.py` dan `src/api/server.py`. Memberikan akurasi eksekusi alat tertinggi (98.0%) dengan konsumsi VRAM hanya 3.015 MiB, menjamin nol swapping di WSL2.

### 2.2 "Can Small Language Models Use What They Retrieve? An Empirical Study of Retrieval Utilization Across Model Scale" (Pandey, 2026)
- **Penulis**: Sanchit Pandey
- **Publikasi**: *arXiv preprint*, arXiv:2603.11513 (2026)
- **Temuan Kunci**:
  - Menguji kapasitas utilisasi bukti dokumen temu balik lintas skala parameter (360M hingga 8B).
  - Model di bawah 2B parameter sering gagal memanfaatkan bukti yang diambil secara akurat dan rentan teralihkan (*retrieval distraction*).
  - Skala 3B–4B merupakan *critical sweet spot* di mana kemampuan grounding fakta melonjak tajam dan mampu menyaingi model 7B.
- **Dampak pada FTMM COMPASS**:
  - Mengonfirmasi secara ilmiah hasil eksperimen Exp-022 dan Exp-024: Qwen2.5-1.5B runtuh pada penalaran tool (error rate 66–74%), sementara kelas 3B–4B (Qwen2.5-3B dan Bonsai-4B) berhasil mempertahankan akurasi $>92\%$.
