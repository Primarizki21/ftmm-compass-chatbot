# Pilar 7 & 8: Multi-Dimensional Evaluation & Ground Truth Alignment

Dokumen ini mendokumentasikan landasan metodologis evaluasi kuantitatif sistem pada **Master Ground Truth 449 QA** menggunakan kerangka evaluasi terstandarisasi.

---

## 1. Latar Belakang: Mengapa Evaluasi RAG Wajib Multi-Dimensi?
Mengukur performa chatbot akademis tidak cukup hanya menggunakan akurasi klasifikasi atau perplexity teks. Diperlukan dekomposisi metrik berstandar internasional yang membedakan:
1. Kualitas Temu Balik (*Retrieval Quality*): Apakah silabus/pasal yang relevan berhasil ditemukan di ranking teratas?
2. Kualitas Generasi (*Generation Quality*): Apakah jawaban model setia pada konteks yang ditemukan (*grounded*) atau menghasilkan halusinasi?
3. Kualitas Semantik (*Semantic Closeness*): Seberapa dekat makna jawaban sistem dengan ground truth kurikulum institusi?

---

## 2. Literatur Ilmiah Utama & Analisis Mendalam

### 2.1 "RAGAs: Automated Evaluation of Retrieval Augmented Generation" (Es et al., EACL 2024)
- **Penulis**: Shahul Es, Jithin James, Luis Espinosa-Anke, Steven Schockaert
- **Publikasi**: *Proceedings of the 18th Conference of the European Chapter of the Association for Computational Linguistics (EACL 2024)*, pp. 150–158
- **Identifikasi**: DOI: [10.18653/v1/2024.eacl-demo.16](https://doi.org/10.18653/v1/2024.eacl-demo.16) | Sitasi: 608
- **Formulasi Metrik Kunci**:
  - **Faithfulness**:
    $$F = \frac{|\text{Klaim terverifikasi dalam konteks}|}{|\text{Total klaim dalam jawaban generatif}|}$$
  - **Answer Relevance**: Dihitung dari kemiripan kosinus antara embedding kueri asli dengan $n$ kueri sintetis yang dibangkitkan dari jawaban:
    $$AR = \frac{1}{n} \sum_{i=1}^n \cos(E(q), E(q_i^{\text{synth}}))$$
- **Dampak pada FTMM COMPASS**:
  - Diadopsi pada modul evaluasi `src/evaluation/metrics.py` untuk mengukur faktualitas jawaban secara otomatis pada 449 QA Master Ground Truth.

### 2.2 "BERTScore: Evaluating Text Generation with BERT" (Zhang et al., ICLR 2020)
- **Penulis**: Tianyi Zhang, Varsha Kishore, Felix Wu, Kilian Q. Weinberger, Yoav Artzi
- **Publikasi**: *International Conference on Learning Representations (ICLR 2020)*
- **Identifikasi**: arXiv:[1904.09675](https://arxiv.org/abs/1904.09675) | Sitasi: 2865
- **Formulasi Metrik Kunci**:
  - Menghitung kecocokan token menggunakan representasi kontekstual BERT melalui greedy matching:
    $$R_{\text{BERT}} = \frac{1}{|x|} \sum_{x_i \in x} \max_{y_j \in y} \mathbf{x}_i^T \mathbf{y}_j, \quad P_{\text{BERT}} = \frac{1}{|y|} \sum_{y_j \in y} \max_{x_i \in x} \mathbf{x}_i^T \mathbf{y}_j$$
    $$F1_{\text{BERT}} = 2 \frac{P_{\text{BERT}} \cdot R_{\text{BERT}}}{P_{\text{BERT}} + R_{\text{BERT}}}$$
- **Dampak pada FTMM COMPASS**:
  - Digunakan untuk mengukur keselarasan semantik jawaban model terhadap jawaban referensi ground truth di `scripts/evaluate_cag_rag_hybrid.py` dan `scripts/evaluate_gt_master_rag_cag.py`.
