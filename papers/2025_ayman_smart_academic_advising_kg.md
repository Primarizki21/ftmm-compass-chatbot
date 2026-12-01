---
title: "Building a Smart Academic Advising Chatbot with LLMs and Knowledge Graphs: A Case Study at Nile University"
authors: "Ganna Ayman, Hana Ehab, Mariam Alaa, Mariam Mohamed"
year: 2025
venue: "International Conference on Machine Intelligence and Smart Innovation (ICMISI)"
doi: "https://doi.org/10.1109/icmisi65108.2025.11115413"
citations: 0
dimension: "Dimensi 7: Academic Advising & Knowledge Representation"
code_mapping: "data/courses_catalog.json & src/knowledge/catalog.py"
---

# Building a Smart Academic Advising Chatbot with LLMs and Knowledge Graphs: A Case Study at Nile University

## 1. Executive Metadata & Citation
- **Penulis**: Ganna Ayman, Hana Ehab, Mariam Alaa, Mariam Mohamed
- **Tahun & Venue**: 2025 — *International Conference on Machine Intelligence and Smart Innovation (ICMISI)*
- **Digital Object Identifier (DOI)**: [https://doi.org/10.1109/icmisi65108.2025.11115413](https://doi.org/10.1109/icmisi65108.2025.11115413)
- **Tingkat Dampak Ilmiah**: Sitasi: 0 (Terverifikasi OpenAlex)
- **Dimensi Arsitektur FTMM**: **Dimensi 7: Academic Advising & Knowledge Representation**
- **Pemetaan Modul Kode**: `data/courses_catalog.json & src/knowledge/catalog.py`

---

## 2. Abstrak Resmi (Peer-Reviewed)
> Academic counsel is substantial in the field of higher education as it assists students in making the right choices of subjects, lists of prerequisites, and sets a schedule for graduation. The challenges traditional advising methods face include limited advisor availability, high student-to-advisor ratios and delays in addressing individual needs. In this research the chatbot designed for academic advising at the ITCS Big Data track at the Nile University is presented. The system is founded on Large Language Models integrated with Knowledge Graphs which helps it to be more precise, reliable and time-saving. The chatbot uses LLMs to answer queries written in natural languages, then these are translated into Cypher queries which are used to the Neo4j Knowledge Graph. This fact bolsters the precision and context-dependency of the responses. The primary test has showed 94.6% of the accuracy in answering student queries and lowering advisor workload for routine tasks by 2.6 seconds per interaction. Thus, the chatbot has the potential to take the advising journey to the next level by saving time and being more accessible. The future project will include offering multilingual support and solving the query ambiguities, and also it will be necessary to establish a more friendly connection with institutional systems that put the chatbot to work. It thus is an innovative proposal that shows the way to scalable and transformative academic advising in higher education.

---

## 3. Landasan Teoretis & Formulasi Matematis
Pemodelan relasi kurikulum (Mata Kuliah $\xrightarrow{\text{prerequisite}}$ Mata Kuliah $\xrightarrow{\text{offered_in}}$ Semester) dalam graf relasional, dipadukan dengan modul pemrosesan bahasa alami untuk menjawab pertanyaan penasihatan akademik mahasiswa.

---

## 4. Problem Statement & Research Gap
Implementasi sistem penasihat akademik cerdas berbasis LLM yang diintegrasikan dengan Knowledge Graph kurikulum institusi untuk memandu pendaftaran mata kuliah mahasiswa.

---

## 5. Relevansi Konkret & Justifikasi Arsitektur FTMM COMPASS
Menjadi studi kasus pembanding (*benchmark case study*) relevan yang membuktikan keharusan struktur kurikulum resmi 369 mata kuliah sebagai basis data terstruktur yang terverifikasi (SSOT) dalam chatbot akademik fakultas.
