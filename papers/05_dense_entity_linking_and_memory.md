# Pilar 5: Dense Entity Linking & Dialogue State Tracking

Dokumen ini mendokumentasikan landasan ilmiah untuk **Dense Gazetteer Linking** dan **Conversation Memory State Tracking** pada sistem FTMM COMPASS.

---

## 1. Latar Belakang Masalah: Kerapuhan Regex pada Bahasa Slang Mahasiswa
Dalam interaksi nyata di lingkungan kampus, mahasiswa kerap menggunakan ragam bahasa informal, akronim non-standar, ejaan slang, dan anafora implisit tanpa pronomina:
- *"visdaat semester berapa?"* $\to$ Visualisasi Data (TSD202).
- *"kalau setelah itu apa prasyaratnya?"* $\to$ Anafora elipsis (*latent ellipsis*) terhadap mata kuliah sebelumnya.
Pendekatan konvensional berbasis ekspresi reguler (regex) dan pencocokan substring terbukti sangat rapuh (*brittle*), gagal mengenali variasi parafrasa, dan memicu salah tangkap rute (*routing misclassification*).

---

## 2. Literatur Ilmiah Utama & Analisis Mendalam

### 2.1 "Scalable Zero-shot Entity Linking with Dense Entity Retrieval" (Wu et al., EMNLP 2020)
- **Penulis**: Ledell Wu, Fabio Petroni, Martin Josifoski, Sebastian Riedel, Luke Zettlemoyer
- **Publikasi**: *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 6397–6407
- **Identifikasi**: DOI: [10.18653/v1/2020.emnlp-main.519](https://doi.org/10.18653/v1/2020.emnlp-main.519) | Sitasi: 384
- **Temuan Kunci**:
  - Menghubungkan sebutan entitas (entity mentions) ke entri kanonik menggunakan representasi ruang laten bi-encoder:
    $$s(m, e) = \mathbf{u}_m^T \mathbf{v}_e = f(m)^T g(e)$$
  - Mampu melakukan pemetaan zero-shot tanpa memerlukan tabel sinonim eksplisit yang besar.
- **Dampak pada FTMM COMPASS**:
  - Diadopsi pada `DenseGazetteerLinker` (`src/engine/memory.py`): Sebutan mata kuliah dari mahasiswa di-embed dan dipetakan terhadap vektor representasi kanonik 369 mata kuliah kurikulum resmi via dot-product BLAS ($<0.2\text{ ms}$).

### 2.2 "MultiWOZ - A Large-Scale Multi-Domain Wizard-of-Oz Dataset for Task-Oriented Dialogue Modelling" (Budzianowski et al., EMNLP 2018)
- **Penulis**: Paweł Budzianowski, Tsung-Hsien Wen, Bo-Hsiang Tseng, Iñigo Casanueva, Stefan Ultes, Osman Ramadan, Milica Gašić
- **Publikasi**: *Proceedings of the 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 5016–5026
- **Identifikasi**: DOI: [10.18653/v1/d18-1547](https://doi.org/10.18653/v1/d18-1547) | Sitasi: 1024
- **Temuan Kunci**:
  - Menyusun standar Dialogue State Tracking (DST) di mana preferensi dan kendala pengguna diakumulasikan lintas giliran (*belief state tracking*) untuk memandu respons sistem yang koheren.
- **Dampak pada FTMM COMPASS**:
  - Diadopsi pada `ConversationMemoryManager` (`src/engine/memory.py`): Melacak state profil mahasiswa (prodi, semester, IPS, peminatan) dan topik aktif dalam buffer sliding window 6 giliran, menghasilkan keberhasilan resolusi anafora hingga 100% (Exp-019).
