# Pilar 2: Hybrid RAG-CAG Architecture (Retrieval vs Context Caching)

Dokumen ini mendokumentasikan literatur ilmiah yang mendasari arsitektur inti **Hybrid RAG-CAG (Retrieval-Augmented Generation + Cache-Augmented Generation)** pada sistem FTMM COMPASS.

---

## 1. Paper Utama & Analisis Mendalam

### 1.1 "Don't Do RAG: When Cache-Augmented Generation is All You Need for Knowledge Tasks" (Chan et al., WWW 2025)
- **Penulis:** Brian J. Chan, Chao-Ting Chen, Jui-Hung Cheng, Hen-Hsen Huang
- **Publikasi:** *Proceedings of the ACM Web Conference 2025 (WWW '25)*, pp. 893–897
- **Identifikasi:** DOI: [10.1145/3701716.3715490](https://doi.org/10.1145/3701716.3715490) | arXiv:[2412.15605](https://arxiv.org/abs/2412.15605)
- **Intisari & Temuan Ilmiah:**
  - Paper ini memperkenalkan paradigma **Cache-Augmented Generation (CAG)** sebagai alternatif mutlak terhadap RAG konvensional untuk basis pengetahuan yang **berukuran kecil, stabil, berfrekuensi akses tinggi, dan berstruktur regulasi**.
  - **Mekanisme CAG:**
    1. Seluruh korpus pengetahuan dimuat langsung ke dalam context window LLM dalam satu sesi pemanasan (*pre-warming / prefill pass*).
    2. Tensor Key-Value (KV Cache) dari transformer disimpan secara persisten di VRAM/RAM.
    3. Setiap kueri pengguna berikutnya langsung menggunakan KV-cache prefix tersebut tanpa melalui tahapan retrieval, reranking, atau vector database lookup.
  - **Keunggulan Matematis CAG:**
    - *Zero Retrieval Latency*: Mengeliminasi 100% latensi pencarian vektor FAISS/BM25 ($0\text{ ms}$).
    - *Zero Chunking & Boundary Errors*: Menghilangkan risiko hilangnya konteks akibat pemotongan dokumen (*chunk fragmentation*).
    - *Deterministic Regulation Adherence*: Menjamin kepatuhan mutlak pada aturan baku (seperti aturan batas SKS dan evaluasi putus studi).
  - **Batasan CAG (Kapan RAG Tetap Dibutuhkan):**
    - CAG tidak dapat menangani korpus yang terlalu besar (*exceed context window*), data dinamis yang sering berubah, atau pencarian silabus ratusan mata kuliah spesifik.
  - **Dampak pada Arsitektur FTMM COMPASS:**
    - Landasan resmi rute **Pure CAG** (`src/engine/pure_cag.py` & rute `REGULATION_SOP` pada decider): Basis data regulasi fakultas (Pasal 5.4 batas SKS, syarat yudisium, aturan remidi) dimuat dalam context prefix ter-cache untuk inferensi deterministik berkecepatan tinggi.

---

### 1.2 "CAIDA: Practical Hybrid Retrieval Agent" (Hamza & Ajam, ACM 2026)
- **Penulis:** T. Hamza, M. Ajam
- **Publikasi:** ACM Conference on Information and Knowledge Management (2026)
- **Intisari & Temuan Ilmiah:**
  - Mengkaji kegagalan arsitektur tunggal (Pure RAG yang lambat dan rentan *retrieval misses* vs Pure CAG yang terbatas kapasitas konteksnya).
  - Penulis mengusulkan sistem hibrida terorkestrasi: kueri diklasifikasikan secara semantik di gerbang depan oleh router berlatensi rendah untuk menentukan apakah kueri memerlukan:
    1. Context Caching (FAQ / Regulasi statis).
    2. Dense Vector Retrieval (Data katalog granular).
    3. Hibrida (Aturan dasar via Cache + Kandidat entitas via Retrieval).
  - **Dampak pada Arsitektur FTMM COMPASS (Dasar Ilmiah Exp-001 & Exp-019):**
    - Diadopsi sebagai arsitektur kanonik **UnifiedChatEngine** (`src/engine/unified_engine.py`):
      * Pertanyaan regulasi SOP FTMM $\to$ **Rute CAG** (`REGULATION_SOP`, 0ms retrieval).
      * Pencarian silabus mata kuliah & prasyarat $\to$ **Rute RAG** (FAISS Dense Vector).
      * Perencanaan studi multi-semester $\to$ **Rute Hybrid** (Aturan batas SKS via CAG + plotting katalog matkul via CSP Solver).

---

## 2. Tabel Komparasi RAG vs CAG vs Hybrid RAG-CAG

| Parameter Desain | Pure RAG (FAISS IndexFlatIP) | Pure CAG (Context Prefix Cache) | Hybrid RAG-CAG (FTMM COMPASS) |
|---|---|---|---|
| **Target Data** | Granular, dinamis (369 katalog matkul) | Statis, frekuensi tinggi (Regulasi SOP) | Terstratifikasi (Aturan SOP + Katalog matkul) |
| **Retrieval Overhead** | $25–45\text{ ms}$ (FAISS dense lookup) | **$0.0\text{ ms}$** (Pre-warmed KV cache) | **$0\text{ ms}$ (CAG) / $25\text{ ms}$ (RAG)** |
| **Konsumsi Context LLM** | Kecil (hanya top-k chunks: ~500 token) | Besar (seluruh teks regulasi: ~1.500 token) | Adaptif sesuai klasifikasi System-1 Decider |
| **Risiko Chunk Misalignment** | Ada (pemotongan teks prasyarat) | **Nol** (Dokumen utuh terlihat oleh LLM) | **Nol** (Tools deterministik + KV cache) |
| **Akurasi Tugas Kompleks** | $60.0\%$ (Exp-001) | $63.3\%$ (Exp-001) | **$78.3–100.0\%$** (Exp-001 & Exp-020) |
