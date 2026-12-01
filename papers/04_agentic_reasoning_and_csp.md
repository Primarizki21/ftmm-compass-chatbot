# Pilar 4: Agentic Reasoning & Neuro-Symbolic CSP Degree Planner

Dokumen ini mendokumentasikan literatur ilmiah yang mendasari perancangan **Neuro-Symbolic CSP Planner** dan **ReAct Tool-Calling Loop** pada sistem FTMM COMPASS.

---

## 1. Latar Belakang Masalah & Research Gap
Model bahasa generatif murni (LLM/SLM) memiliki kelemahan mendasar dalam penalaran berbatas ketat (*constraint satisfaction*) dan aritmatika akumulatif. Ketika diminta menyusun rencana studi multi-semester (144 SKS), LLM murni cenderung:
1. Menghasilkan *hallucinated courses* (mata kuliah fiktif atau kode yang salah).
2. Melanggar relasi graf asiklik terarah (DAG) prasyarat mata kuliah (misal mengambil Kalkulus II sebelum lulus Kalkulus I).
3. Melanggar batasan paritas semester (mata kuliah ganjil diplot di semester genap).
4. Melanggar kuota batas beban SKS per semester (Pasal 5.4 Regulasi Akademik UNAIR).

Oleh karena itu, arsitektur FTMM COMPASS mengadopsi paradigma **Neuro-Symbolic AI (Gelombang ke-3 AI)**: memisahkan pemahaman semantik bahasa alami (Neural Perception) dari mesin penyelesaian aturan deterministik (Symbolic CSP Solver).

---

## 2. Literatur Ilmiah Utama & Analisis Mendalam

### 2.1 "On the Planning Abilities of Large Language Models: A Critical Investigation" (Valmeekam et al., NeurIPS 2023)
- **Penulis**: Karthik Valmeekam, Matthew Marquez, Sarath Sreedharan, Subbarao Kambhampati
- **Publikasi**: *Advances in Neural Information Processing Systems (NeurIPS 2023)*
- **Identifikasi**: DOI: [10.52202/075280-3320](https://doi.org/10.52202/075280-3320) | Sitasi: 94
- **Temuan Kunci**:
  - LLM generatif otonom memiliki tingkat keberhasilan di bawah 3% pada tugas perencanaan dengan batasan kaku.
  - LLM tidak dapat memverifikasi keabsahan rencananya sendiri secara deterministik (*inability to self-verify combinatorial correctness*).
- **Dampak pada FTMM COMPASS**:
  - Membuktikan secara ilmiah keharusan mendelegasikan fungsi `generate_degree_plan` ke modul penyelesai simbolik deterministik di `src/engine/tools/academic_tools.py`.

### 2.2 "Neurosymbolic AI: The 3rd Wave" (d'Avila Garcez & Lamb, AI Review 2023)
- **Penulis**: Artur d'Avila Garcez, Luís C. Lamb
- **Publikasi**: *Artificial Intelligence Review (Springer 2023)*, 56(11), pp. 12387–12406
- **Identifikasi**: DOI: [10.1007/s10462-023-10448-w](https://doi.org/10.1007/s10462-023-10448-w) | Sitasi: 507
- **Temuan Kunci**:
  - Paradigma AI masa depan menggabungkan sistem pembelajar statistik mendalam (persepsi, ekstraksi niat) dengan sistem deduksi simbolik berbasis aturan (kepatuhan formal, auditabilitas).
- **Dampak pada FTMM COMPASS**:
  - Arsitektur terpadu: Sistem neural (Ollama embedding + SLM) mengekstrak profil minat mahasiswa, kemudian CSP solver deterministik mengeksekusi topologis kurikulum 144 SKS tanpa kompromi logika.

### 2.3 "ReAct: Synergizing Reasoning and Acting in Language Models" (Yao et al., ICLR 2023)
- **Penulis**: Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao
- **Publikasi**: *International Conference on Learning Representations (ICLR 2023)*
- **Identifikasi**: arXiv:[2210.03629](https://arxiv.org/abs/2210.03629)
- **Temuan Kunci**:
  - Siklus interaktif *Thought $	o$ Action $	o$ Observation* memungkinkan LLM berinteraksi dengan lingkungan luar (API eksternal dan basis data) untuk memotong propagasi halusinasi.
- **Dampak pada FTMM COMPASS**:
  - Diadopsi pada `src/engine/react_agent.py` di mana agent memanggil 4 tool fisik (`search_courses`, `validate_prerequisites_dag`, `calculate_sks_limit`, `generate_degree_plan`).

---

## 3. Formulasi Matematis Constraint Satisfaction Problem (CSP)
Sistem Degree Planner dimodelkan sebagai tupel formal $\langle X, D, C \rangle$:
- $X = \{m_1, m_2, \dots, m_N\}$: Himpunan mata kuliah kurikulum resmi prodi.
- $D_i \in \{1, 2, \dots, 8\}$: Domain semester penawaran mata kuliah $m_i$.
- $C = \{C_{\text{prereq}}, C_{\text{parity}}, C_{\text{sks}}, C_{\text{religion}}\}$:
  1. $C_{\text{prereq}}$: $\forall (u, v) \in E_{\text{DAG}}, \quad \text{sem}(u) < \text{sem}(v)$ (Prasyarat wajib diselesaikan di semester sebelumnya).
  2. $C_{\text{parity}}$: $\text{sem}(m_i) \equiv \text{offered_parity}(m_i) \pmod 2$ (Kepatuhan semester ganjil/genap).
  3. $C_{\text{sks}}$: $\sum_{m \in \text{Plan}(s)} \text{sks}(m) \le \text{MaxSKS}(s)$ (Beban maksimal $\le 24$ SKS sesuai IPS).
  4. $C_{\text{religion}}$: $|\{m \in \text{Plan} \mid m \in \text{Agama}\}| = 1$ (Dedup mata kuliah agama tunggal).
