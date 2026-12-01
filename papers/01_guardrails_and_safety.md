# Pilar 1: Guardrails, Safety Boundary & Intent Disambiguation

Dokumen ini mendokumentasikan literatur ilmiah terkait sistem pertahanan, batas semantik, mitigasi halusinasi, dan deteksi kueri di luar cakupan (*Out-of-Scope / Out-of-Domain Detection*) untuk aplikasi Large Language Models (LLM) dan sistem RAG.

---

## 1. Paper Utama & Analisis Mendalam

### 1.1 "No Free Lunch with Guardrails" (Kumar et al., 2025)
- **Penulis:** Divyanshu Kumar, Nitin Aravind Birur, Tanay Baswa, Sahil Agarwal, Prashanth Harshangi
- **Identifikasi:** arXiv:2504.00441 (cs.CR) | [Tautan arXiv](https://arxiv.org/abs/2504.00441)
- **Intisari & Temuan Ilmiah:**
  - Paper ini mengeksplorasi trade-off fundamental antara keamanan (*security*), keterpakaian (*usability*), dan overhead latensi dalam penerapan guardrails pada LLM komersial dan open-source.
  - **Dilema "No Free Lunch":** Meningkatkan ambang keamanan (*security threshold*) secara linear meningkatkan penolakan salah (*False Refusal Rate / FRR*) terhadap kueri pengguna yang sah. Sebaliknya, melonggarkan guardrails untuk meningkatkan keluwesan percakapan membuka celah bagi serangan adversarial (jailbreak) dan pembelokan fungsi (*scope drift*).
  - **Dampak pada Arsitektur FTMM COMPASS:**
    - Membenarkan keputusan memisahkan Tier 1 (deterministic syntax filter 0ms) dari Tier 2 (continuous cosine margin semantic gate).
    - Menolak penggunaan single-threshold gating; sistem wajib menggunakan *dual-margin boundary* (margin selisih $s_{ac} - s_{ood} > \text{margin}$) untuk menjaga FRR tetap 0.0% pada bahasa slang mahasiswa tanpa mengorbankan keamanan.

---

### 1.2 "RAG Makes Guardrails Unsafe? Investigating Robustness of Guardrails under RAG-style Contexts" (She et al., 2025)
- **Penulis:** Yining She, Daniel W. Peterson, Marianne Menglin Liu
- **Identifikasi:** arXiv:2510.05310 (cs.CL) | [Tautan arXiv](https://arxiv.org/abs/2510.05310)
- **Intisari & Temuan Ilmiah:**
  - Meneliti bagaimana keberadaan konteks hasil retrieval (RAG chunks) dapat melemahkan atau mengecoh sistem guardrail berbasis semantik.
  - **Fenomena *Semantic Vocabulary Overlap*:** Ketika korpus retrieval memuat terminologi domain khusus (seperti persamaan sains, kode komputer, atau regulasi hukum), model guardrail sering kali mengasumsikan kueri pengguna "aman" karena vektor semantiknya tumpang-tindih (*overlap*) dengan dokumen resmi yang sah.
  - **Dampak pada Arsitektur FTMM COMPASS (Dasar Ilmiah Exp-018):**
    - Ini menjawab secara gamblang mengapa kueri *"turunkan rumus mekanika kuantum"* atau *"hitung efisiensi siklus carnot"* bisa lolos di Tier 2: karena kurikulum Rekayasa Nanoteknologi (RN) dan Teknik Elektro (TE) memuat istilah fisika dan termodinamika tersebut.
    - Solusi yang direkomendasikan paper: Guardrail tidak boleh hanya menguji kesamaan topik (*topic similarity*), melainkan wajib menguji **Task-Oriented Intent** (apakah kueri meminta aksi pengerjaan soal/problem solving vs meminta metadata informasi kurikulum).

---

### 1.3 "NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails" (Rebedea et al., NVIDIA, 2023)
- **Penulis:** Traian Rebedea, Razvan Dinu, Makesh Sreedhar, Christopher Parisien, Jonathan Cohen
- **Identifikasi:** arXiv:2310.10501 (cs.CL) | [Tautan arXiv](https://arxiv.org/abs/2310.10501)
- **Intisari & Temuan Ilmiah:**
  - Memperkenalkan kerangka kerja open-source **NeMo Guardrails** yang menggunakan bahasa pemodelan dialog deklaratif bernama **Colang**.
  - Mengelompokkan guardrail ke dalam 5 tipe rel (*rails*):
    1. *Input Rails*: Memblokir atau memodifikasi input pengguna sebelum menyentuh LLM (topik terlarang, jailbreak).
    2. *Dialog Rails*: Mengarahkan percakapan mengikuti alur kanonik (*canonical conversational flows*).
    3. *Retrieval Rails*: Memvalidasi dan menyaring potongan dokumen hasil RAG sebelum diinjeksikan ke prompt.
    4. *Execution Rails*: Membatasi parameter dan payload saat LLM memanggil tools/API eksternal.
    5. *Output Rails*: Memeriksa fakta (*fact-checking*) dan anti-halusinasi sebelum jawaban dikembalikan ke pengguna.
  - **Dampak pada Arsitektur FTMM COMPASS:**
    - Diadopsi langsung pada **Tier 3 Guardrails** (`src/guardrails/tier3_nemo_rails.py` dan `src/guardrails/config/academic_flows.co`) untuk menetapkan alur dialog kanonik percakapan akademik FTMM UNAIR.

---

### 1.4 "Out-of-Domain Intent Detection Considering Multi-Turn Dialogue Contexts" (Lang et al., ACL Findings 2023)
- **Penulis:** Hao Lang, Yinhe Zheng, Binyuan Hui, Fei Huang, Yongbin Li
- **Identifikasi:** arXiv:2305.03237 (cs.CL) | ACL 2023 Findings | [Tautan arXiv](https://arxiv.org/abs/2305.03237)
- **Intisari & Temuan Ilmiah:**
  - Deteksi Out-of-Domain (OOD) tradisional umumnya bersifat *single-turn*, mengabaikan konteks dialog sebelumnya. Pada dialog nyata, kueri telegrafis atau elipsis (contoh: *"kalau yang ini gimana?"*) tampak seperti OOD jika dievaluasi mandiri, namun sepenuhnya in-scope bila digabungkan dengan konteks giliran sebelumnya.
  - Penulis mengusulkan pemodelan representasi kontekstual multi-turn bertingkat untuk menjaga akurasi OOD detection pada percakapan dinamis.
  - **Dampak pada Arsitektur FTMM COMPASS (Dasar Ilmiah Exp-009 & Exp-019):**
    - Memvalidasi desain pipeline di mana **Query Contextualization** via `ConversationMemoryManager` dijalankan sebelum evaluasi Tier 2 Semantic Gate, memastikan kueri elipsis mahasiswa (*"kalau TE gimana?"*) diinjeksikan tag konteks aktif sebelum dinilai batas OOD-nya.

---

## 2. Sintesis Komparasi Arsitektur Guardrail

| Dimensi Evaluasi | Regex / Rule-Based (Tradisional) | Monolithic LLM Rail (Prompt-based) | Cascaded Multi-Tier (FTMM COMPASS) |
|---|---|---|---|
| **Latensi Eksekusi** | $\approx 0\text{ ms}$ | $1.000–3.000\text{ ms}$ per turn | $\mathbf{0.0–35.0\text{ ms}}$ (P50 31 ms) |
| **Ketahanan Slang/Parafrasa** | Sangat Ringkih (*Brittle*, gagal total) | Sangat Tinggi | **Sangat Tinggi** (Continuous Cosine Space) |
| **False Refusal Rate (FRR)** | Tinggi pada variasi kata baru | Moderat (sering over-defensive) | **0.0%** (Tervalidasi di Exp-016 & Exp-019) |
| **Konsumsi VRAM / Resource** | 0 MiB | Memakan context LLM (~500 token) | **In-memory BLAS matrix dot product (<0.1 ms)** |
| **Penanganan Overlap Sains** | Gagal (terjebak kata kunci) | Rentan halusinasi instruksi | **Task-Oriented Dual-Centroid Disambiguation** |
