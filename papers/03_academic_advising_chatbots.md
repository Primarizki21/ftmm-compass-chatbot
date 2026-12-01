# Pilar 3: Academic Advising & Profile-Aware Educational Chatbots

Dokumen ini mendokumentasikan literatur ilmiah peer-reviewed dan preprint terkini (2025–2026) mengenai sistem penasihat akademik berbasis Large Language Models (LLM), RAG, pemodelan profil mahasiswa (*student profiling*), dan navigasi kurikulum universitas.

---

## 1. Paper Utama & Analisis Mendalam

### 1.1 "A Locally Deployed RAG-Based Academic Advising System for Course Selection" (Li & Iwata, 2026)
- **Penulis:** Feng Li, Yoritaka Iwata
- **Identifikasi:** arXiv:2606.02983 (cs.HC / cs.AI) | [Tautan arXiv](https://arxiv.org/abs/2606.02983)
- **Intisari & Temuan Ilmiah:**
  - Menyoroti tantangan mahasiswa dalam menyusun urutan pengambilan mata kuliah (*course sequencing*) yang tepat akibat kelebihan informasi (*information overload*) dan keterbatasan kognitif terhadap relasi prasyarat.
  - Institusi pendidikan tinggi sering kekurangan staf penasihat akademik (*academic advisor*) untuk melayani bimbingan satu-per-satu.
  - Penulis mengusulkan sistem RAG yang **dideploy secara lokal (*on-premise / local deployment*)** demi menjaga kerahasiaan data mahasiswa (*privacy-preserving*), yang mengintegrasikan informasi silabus terstruktur untuk memandu pemilihan mata kuliah, pemahaman prasyarat, dan rencana studi personal.
  - **Dampak pada Arsitektur FTMM COMPASS:**
    - Memvalidasi desain sistem FTMM COMPASS yang berjalan 100% lokal (Local Ollama daemon di WSL2/Server lokal FTMM) tanpa mengirim data akademik mahasiswa ke API cloud pihak ketiga (OpenAI/Anthropic).
    - Membenarkan pemisahan representasi silabus menjadi chunk terstruktur berbasis baris-dan-kolom (TaBERT/RAT-SQL chunking).

---

### 1.2 "hoBIT: A Profile-Aware Retrieval-Augmented Chatbot for University Academic Advising" (Kim et al., 2026)
- **Penulis:** Yoonseo Kim, Seongmin Lee, Joongheon Kim, SeongKu Kang (Korea University)
- **Identifikasi:** arXiv:2608.26604 (cs.CL / cs.AI) | [Tautan arXiv](https://arxiv.org/abs/2608.26604)
- **Intisari & Temuan Ilmiah:**
  - Mengungkap kelemahan fatal sistem RAG standar yang bersifat buta-profil (*profile-blind retrievers*): pertanyaan yang sama persis (misal *"Apakah mata kuliah Metodologi Penelitian wajib diambil?"*) membutuhkan jawaban yang sama sekali berbeda tergantung **program studi mahasiswa, angkatan/tahun masuk, dan peminatan**.
  - RAG standar sering mengambil potongan teks kurikulum yang valid namun keliru secara konteks (*inapplicable evidence*) karena berasal dari jurusan yang salah.
  - **Metodologi proFILL (*Progressive Profile Acquisition*):** Alih-alih meminta mahasiswa mengisi formulir profil lengkap di awal, sistem secara progresif mengekstrak dan mengakumulasikan atribut profil (prodi, semester, riwayat lulus) dari dialog, lalu menggunakan state profil tersebut untuk mengondisikan ruang pencarian indeks vektor.
  - **Dampak pada Arsitektur FTMM COMPASS (Dasar Ilmiah Exp-009 & Exp-020):**
    - Identik dengan modul `ConversationMemoryManager` (`src/engine/memory.py`) dan `student_profile` di FTMM COMPASS: sistem menyuntikkan header `[KONTEKS AKTIF: Prodi=..., Semester=...]` dan menggunakan `normalize_program_studi` untuk menyaring FAISS retrieval agar mata kuliah antar prodi tidak saling bocor.

---

### 1.3 "Building a Smart Academic Advising Chatbot with LLMs and Knowledge Graphs" (Ayman et al., 2025)
- **Penulis:** Ganna Ayman, Hana Ehab, Mariam Alaa, et al.
- **Identifikasi:** OpenAlex ID: [W4413322321](https://openalex.org/W4413322321) (Nile University Case Study)
- **Intisari & Temuan Ilmiah:**
  - Menggabungkan kekuatan penalaran fleksibel LLM dengan kepastian struktural **Knowledge Graph (KG)** untuk kurikulum universitas.
  - Model bahasa murni sering berhalusinasi pada aturan kelulusan dan rantai prasyarat multi-tingkat. Dengan menghubungkan LLM ke representasi graf deterministik (*Deterministic Graph Traversal*), akurasi validasi prasyarat mencapai 100%.
  - **Dampak pada Arsitektur FTMM COMPASS:**
    - Diadopsi langsung pada fungsi `validate_prerequisites_dag` (`src/engine/tools/academic_tools.py`): ReAct Agent tidak diizinkan menebak prasyarat, melainkan wajib mengeksekusi traversal graf deterministik terhadap data prasyarat resmi 5 prodi FTMM.

---

## 2. Sintesis Kebutuhan Fitur Chatbot Akademik Berdasarkan Literatur

| Kebutuhan Literatur | Masalah Tanpa Fitur Tersebut | Solusi Implementasi di FTMM COMPASS |
|---|---|---|
| **Privacy & On-Premise** (Li & Iwata, 2026) | Kebocoran data KRS/IPS mahasiswa ke LLM cloud publik | Ollama native daemon C++ + FAISS CPU in-memory lokal |
| **Profile-Conditioned RAG** (Kim et al., 2026) | Jawaban salah prodi (misal: aturan skripsi TSD tertukar dengan TE) | `DenseGazetteerLinker` + Profile Memory Injection + Filter prodi |
| **Deterministic DAG Rail** (Ayman et al., 2025) | Halusinasi prasyarat (mengizinkan ambil Skripsi tanpa prasyarat) | Tool `validate_prerequisites_dag` via graf kurikulum resmi |
