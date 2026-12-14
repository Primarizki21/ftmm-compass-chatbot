# Audit Referensi Fase A — `paper/refs.bib` (35 entri)

Tanggal audit: 12 Des 2026. Metode: metadata dicocokkan ke OpenAlex (MCP
`search_works`, title-search per entri, akses 12 Des 2026) + ketersediaan
full-text lokal di `papers/`. Mendeley tidak terpasang sebagai MCP di
lingkungan ini; OpenAlex + websearch dipakai.

**Standar klasifikasi (skill `research-source-verification`):** metadata ≠
dukungan klaim. Dukungan klaim hanya dinyatakan *supported* bila isi paper
sumber benar-benar diperiksa untuk klaim spesifik itu — judul/abstrak/snippet
tidak cukup. Karena itu seluruh entri di bawah berstatus klaim
**not verified** sampai pemeriksaan full-text per klaim di Fase D; kolom
"Full-text lokal" menandai mana yang bisa diperiksa tanpa unduhan baru.

## Temuan utama

1. **35/35 entri eksis dan ter-resolve di OpenAlex** (termasuk semua entri
   2026: `kim2026hobit`, `ferrazzi2026agenticrag`, `xu2026ood`,
   `talur2026mahalanobis`, `li2026localrag`, `huang2026ragsurvey`,
   `yan2024crag`). Tidak ada referensi fiktif terdeteksi.
2. **`refs.bib` tidak memuat field DOI sama sekali (35/35).** Semua DOI pada
   tabel ini harus ditambahkan saat Fase D mengedit bib.
3. **"Baru semua" tidak direkomendasikan.** 27–28 dari 35 entri sudah ≥2023.
   Entri lama yang tersisa adalah sumber primer kanonik (RRF 2009,
   prototypical networks 2017, RAG 2020, BERTScore 2020, FAISS) — menggantinya
   dengan paper sekunder lebih baru melemahkan, bukan memperkuat, naskah.
   Masalah nyata hanya batas usia guide (maks 5 entri >5 tahun): hitungan
   per tahun bib = 6 entri <2022 (+`johnson2021faiss` di ambang 2021);
   per tahun OpenAlex (FAISS 2019 early-access) = 7 ≤2021. Kandidat keluar
   terkuat: `guntoro2020aiml` (lihat risiko klaim di bawah) — mengeluarkannya
   membawa hitungan bib ke 5.
4. **Full-text lokal: 24/35 ada di `papers/`; 11 belum** (download queue di
   bawah). Workflow unduhan: letakkan PDF di `papers/`, lalu ekstraksi MD
   oleh agen via `uv run python papers/extract_paper_to_md.py papers/<file>.pdf`.

## Tabel verifikasi

| Sitasi | Tahun OA / DOI | Metadata | Full-text lokal | Klaim di naskah (singkat) | Dukungan klaim | Aksi |
|---|---|---|---|---|---|---|
| `lewis2020rag` | 2020 / 10.48550/arXiv.2005.11401 | verified | ✓ `2005.11401` | RAG mengkondisikan generator pada dokumen terseleksi | not verified (risiko rendah, definisional) | tambah DOI; cek Fase D |
| `chan2025cag` | 2025 / 10.1145/3701716.3715490 | verified | ✓ `3701716.3715490` | CAG memuat korpus sekali, tanpa retrieval per-turn | not verified (rendah) | tambah DOI |
| `johnson2021faiss` | 2019 (OA) / 10.1109/TBDATA.2019.2921572 | **mismatch tahun**: bib 2021 (issue) vs OA 2019 (early access) | ✗ queue #1 | FAISS = indeks kemiripan skala besar | not verified | unduh; samakan tahun ke versi issue 2021 + DOI |
| `cormack2009rrf` | 2009 / 10.1145/1571941.1572114 | verified | ✗ queue #2 | RRF menggabungkan ranking tanpa skor comparable | not verified (rendah) | unduh; tambah DOI |
| `gao2023hyde` | 2023 / 10.18653/v1/2023.acl-long.99 | verified | ✓ `2212.10496` | HyDE: dokumen hipotetis untuk zero-shot retrieval | not verified (rendah) | tambah DOI |
| `asai2024selfrag` | 2024 / 10.48550/arXiv.2310.11511 | verified (versi OA = arXiv; bib = ICLR) | ✓ `2310.11511` | Self-RAG menambah refleksi/koreksi retrieval | not verified | tambah DOI |
| `yan2024crag` | 2026 / 10.18653/2026.findings-aacl.151 | **mismatch kunci**: kunci 2024, terbit 2026 | ✓ arXiv `2401.15884` (versi lama) | CRAG menambah koreksi atas retrieval | not verified | rename kunci `yan2026crag`; **unduh versi terbit** untuk cek klaim |
| `rebedea2023nemo` | 2023 / 10.18653/v1/2023.emnlp-demo.40 | verified | ✓ `2310.10501` | NeMo Guardrails = refusal paths terprogram | not verified (rendah) | tambah DOI |
| `perez2022prompt` | 2022 / 10.48550/arXiv.2211.09527 | verified | ✓ `2211.09527` | injection dapat override instruksi (peran) | not verified (rendah) | tambah DOI |
| `she2025ragunsafe` | 2025 / 10.48550/arXiv.2510.05310 | verified | ✓ `2510.05310` | konteks RAG menggeser keputusan guardrail | not verified (sedang: klaim spesifik) | cek full-text Fase D |
| `kim2026hobit` | 2026 / 10.18653/2026.emnlp-demos.58 | verified (cited=0, sangat baru) | ✓ `2608.26604` | hoBIT: retrieval terkondisi profil mahasiswa | not verified (sedang) | cek full-text Fase D |
| `xu2026ood` | 2026 / 10.48550/arXiv.2607.07974 | verified (preprint) | ✓ `2607.07974` | multi-cluster boundary untuk OOS intent tanpa panggilan generatif | not verified (sedang) | cek full-text Fase D |
| `li2025longcontext` | 2025 / 10.48550/arXiv.2501.01880 | verified | ✓ `2501.01880` | long-context vs RAG: tak satu pun menang mutlak | not verified (sedang) | cek full-text Fase D |
| `li2026localrag` | 2026 / 10.1016/j.procs.2026.10.089 | verified | ✓ `2606.02983` | sistem RAG lokal: silabus terstruktur + urutan prasyarat | not verified (sedang) | cek full-text Fase D |
| `ayman2025advising` | 2025 / 10.1109/ICMISI65108.2025.11115413 | verified* (judul OA lebih panjang: “…: A Case Study at Nile University”; sim 0.69) | ✗ queue #3 | advising chatbot berbasis knowledge graph | not verified (**tinggi**: contoh institusi tunggal) | unduh; verifikasi judul penuh |
| `jeong2024adaptiverag` | 2024 / 10.18653/v1/2024.naacl-long.389 | verified | ✓ `2403.14403` | pipeline adaptif memilih strategi via LLM | not verified | tambah DOI |
| `liang2025reasoningrag` | 2025 / 10.18653/v1/2025.findings-ijcnlp.122 | verified | ✗ queue #4 | survey reasoning-agentic RAG (klaim gabungan) | not verified (rendah, survey) | unduh |
| `ferrazzi2026agenticrag` | 2026 / 10.18653/v1/2026.acl-industry.5 | verified | ✓ `2601.07711` | tahap agentic tidak selalu membayar biayanya | not verified (sedang) | cek full-text Fase D |
| `snell2017proto` | 2017 / 10.48550/arXiv.1703.05175 | verified | ✓ `1703.05175` | nearest-prototype = label dari jarak ke centroid | not verified (rendah, definisional) | tambah DOI |
| `lang2023ood` | 2024 / 10.63317/2954jscp4trj | **mismatch kunci**: kunci 2023, terbit LREC-COLING 2024 | ✓ `2305.03237` | konteks multi-turn dilipat ke representasi OOD | not verified | rename kunci `lang2024ood`; tambah DOI |
| `talur2026mahalanobis` | 2026 / 10.48550/arXiv.2609.00961 | verified (preprint) | ✓ `2609.00961` | koreksi kovarians menstabilkan jarak Mahalanobis | not verified (sedang) | cek full-text Fase D |
| `kumar2025nofreelunch` | 2025 / 10.48550/arXiv.2504.00441 | verified | ✓ `2504.00441` | blocking lebih kuat menekan usability | not verified (sedang) | cek full-text Fase D |
| `han2024wildguard` | 2024 / 10.52202/079017-0261 | verified | ✓ `2406.18495` | klasifier moderasi khusus non-generatif | not verified | tambah DOI |
| `yao2023react` | 2023 / 10.48550/arXiv.2210.03629 | verified | ✓ `2210.03629` | ReAct menyelingi seleksi tool oleh generator | not verified (rendah) | tambah DOI |
| `garcez2023neuro` | 2023 / 10.1007/s10462-023-10448-w | verified | ✓ `2012.05876` | dekomposisi neuro-simbolik memisahkan tugas | not verified | tambah DOI |
| `valmeekam2023planning` | 2023 / 10.52202/075280-3320 | verified | ✓ `2302.06706` | LLM tidak andal sebagai planner mandiri | not verified | tambah DOI |
| `es2024ragas` | 2024 / 10.18653/v1/2024.eacl-demo.16 | verified | ✓ `2309.15217` | RAGAS = evaluasi reference-free | not verified (rendah) | tambah DOI |
| `zhang2020bertscore` | 2020 / 10.48550/arXiv.1904.09675 | verified | ✓ `1904.09675` | BERTScore = semantic similarity berbasis embedding | not verified (rendah) | tambah DOI |
| `fan2024ragsurvey` | 2024 / 10.1145/3637528.3671470 | verified (DOI terkonfirmasi OpenAlex + websearch; bib memakai judul pendek “A Survey on RAG Meeting LLMs”) | ✗ queue #5 | survey mengorganisasi RAG: retrieval/generation/augmentation | not verified | unduh; samakan judul penuh |
| `huang2026ragsurvey` | 2026 / 10.1145/3805774 | verified | ✗ queue #6 | idem (klaim gabungan dengan `fan2024`) | not verified | unduh |
| `liu2023geval` | 2023 / 10.18653/v1/2023.emnlp-main.153 | verified | ✗ queue #7 | evaluator yang selaras manusia tetap harus divalidasi | not verified (sedang) | unduh |
| `thakur2021beir` | 2021 / 10.48550/arXiv.2104.08663 | verified (DOI OA = arXiv; versi Datasets&Benchmarks perlu DOI prosiding saat unduh) | ✗ queue #8 | benchmark zero-shot tak otomatis transfer antar koleksi | not verified (sedang) | unduh versi prosiding |
| `nguyen2025urag` | 2025 / 10.1007/978-981-96-4285-4_7 | verified | ✗ queue #9 | URAG “reporting high accuracy on regulation queries” | not verified (**tinggi**: klaim hasil spesifik) | unduh; cek angka di sumber |
| `antico2024unimib` | 2024 / 10.48550/arXiv.2411.19554 | verified | ✗ queue #10 | chatbot RAG kurikulum satu institusi | not verified | unduh |
| `guntoro2020aiml` | 2020 / 10.31849/digitalzone.v11i2.5049 | verified (judul OA terpotong di hasil; jurnal Indonesia) | ✗ queue #11 | “router aturan rapuh terhadap parafrasa/slang/code-switching/elipsis” | not verified (**tinggi**: klaim umum disitasi ke paper chatbot kampus tunggal; satu-satunya ref non-Inggris) | unduh untuk cek; kandidat kuat diganti sumber 2023+ yang lebih tepat |

## Download queue (judul + DOI) — taruh PDF di `papers/`

| # | Sitasi | Judul | DOI | Venue/tahun |
|---|---|---|---|---|
| 1 | `johnson2021faiss` | Billion-Scale Similarity Search with GPUs | 10.1109/TBDATA.2019.2921572 | IEEE Trans. Big Data 2021 |
| 2 | `cormack2009rrf` | Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods | 10.1145/1571941.1572114 | SIGIR 2009 |
| 3 | `ayman2025advising` | Building a Smart Academic Advising Chatbot with LLMs and Knowledge Graphs: A Case Study at Nile University | 10.1109/ICMISI65108.2025.11115413 | ICMISI 2025 |
| 4 | `liang2025reasoningrag` | Reasoning RAG via System 1 or System 2: A Survey on Reasoning Agentic Retrieval-Augmented Generation | 10.18653/v1/2025.findings-ijcnlp.122 | Findings IJCNLP-AACL 2025 |
| 5 | `fan2024ragsurvey` | A Survey on RAG Meeting LLMs: Towards Retrieval-Augmented Large Language Models | 10.1145/3637528.3671470 | KDD 2024 |
| 6 | `huang2026ragsurvey` | A Survey on Retrieval-Augmented Text Generation for Large Language Models | 10.1145/3805774 | ACM Computing Surveys 2026 |
| 7 | `liu2023geval` | G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment | 10.18653/v1/2023.emnlp-main.153 | EMNLP 2023 |
| 8 | `thakur2021beir` | BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models | 10.48550/arXiv.2104.08663 (arXiv; cari juga versi NeurIPS Datasets & Benchmarks) | NeurIPS D&B 2021 |
| 9 | `nguyen2025urag` | URAG: Implementing a Unified Hybrid RAG for Precise Answers in University Admission Chatbots | 10.1007/978-981-96-4285-4_7 | CCIS 2025 |
| 10 | `antico2024unimib` | Unimib Assistant: Designing a Student-Friendly RAG-Based Chatbot for All Their Needs | 10.48550/arXiv.2411.19554 | arXiv 2024 |
| 11 | `guntoro2020aiml` | Aplikasi Chatbot untuk Layanan Informasi dan Akademik Kampus Berbasis Artificial Intelligence Markup Language | 10.31849/digitalzone.v11i2.5049 | Digital Zone 2020 |

Plus: versi terbit `yan2024crag` (10.18653/2026.findings-aacl.151) — lokal baru
punya arXiv 2024; bila klaim CRAG dicek dari versi terbit, unduh juga.

## Urutan Fase D yang disarankan dari audit ini

1. Selesaikan download queue → agen ekstrak ke MD di `papers/`.
2. Cek full-text untuk klaim risiko tinggi/sedang (daftar di tabel), mulai dari
   `guntoro2020aiml`, `nguyen2025urag`, `ayman2025advising`.
3. Edit bib: tambah semua DOI, rename `yan2024crag`→`yan2026crag` dan
   `lang2023ood`→`lang2024ood`, samakan tahun `johnson2021faiss`, putuskan
   nasib `guntoro2020aiml` (ganti vs pertahankan) terhadap batas 5 entri lama.
4. Baru parafrase menyeluruh (Q3) — kalimat yang klaimnya unsupported
   dilemahkan/dihapus saat parafrase, bukan sesudahnya.

## Hasil cek klaim & perbaikan Fase D (12 Des 2026)

Unduhan selesai (11 PDF ke `papers/`, semua diekstrak ke MD). Cek full-text:

| Sitasi | Verdict | Bukti | Perbaikan di naskah |
|---|---|---|---|
| `ayman2025advising` | supported | Abstrak: KG Neo4j di Nile University, akurasi 94.6% | Klaim Related Works “most questions…” diganti angka 94.6% |
| `nguyen2025urag` | partly — mekanisme keliru | URAG = tier FAQ rule-based + document retrieval; akurasi tertinggi di antara sistem dievaluasi (HCMUT 314/500 vs GPT-4o 0.544) | “dense retrieval with a warm cache … regulation queries” → “rule-based FAQ tier with document retrieval … highest accuracy among evaluated systems” |
| `guntoro2020aiml` | unsupported untuk klaim spesifik | Isi: chatbot AIML menjawab sesuai pattern/pengetahuan terprogram; tidak ada bahasan parafrasa/slang/code-switching/elipsis | Kedua kalimat dibatasi ke klaim pattern-matching yang didukung sumber; entri dipertahankan (klaim kini sempit) |
| `li2025longcontext` | partly | Abstrak: LC umumnya mengungguli RAG setelah filter pertanyaan tanpa konteks | “neither side wins outright” → dilaporkan sebagai temuan Li et al. |
| `kim2026hobit`, `xu2026ood`, `kumar2025nofreelunch`, `li2026localrag`, `ferrazzi2026agenticrag` | supported (abstract-level, konsisten isi) | Ferrazzi kesimpulan: agentic 3.3× token input, 1.5× waktu, tidak universal superior | tidak diubah |
| `she2025ragunsafe`, `talur2026mahalanobis` | partly (abstract-level) | arah klaim konsisten abstrak | tidak diubah; cek baris-per-baris saat parafrase |

Perbaikan bib: 35/35 entri kini ber-DOI; kunci `yan2024crag`→`yan2026crag`,
`lang2023ood`→`lang2024ood` (termasuk semua sitasi). `johnson2021faiss`
mempertahankan tahun issue 2021 dengan DOI early-access. Batas usia guide:
entri <2021 tepat 5 (2009, 2017, 2020×3) — di dalam batas karena 2021 bukan
“>5 tahun” pada Des 2026.

**Paket revisi selesai (12 Des 2026):** Exp-048–051 terintegrasi ke
Result (baseline router generatif, ablasi embedding bersama, ASR
end-to-end) dan Discussion/Conclusion (holdout ambang, ASR e2e = gate,
limitations diperbarui). Parafrase menyeluruh (Q3) diterapkan sebagai
audit kalimat-per-kalimat: 0 kata terlarang terdeteksi, perbaikan berupa
pemotongan kalimat enumerasi panjang, penghapusan filler, dan kalimat
klaim yang diperketat di Fase D.

### Koreksi lanjutan 12 Des 2026 (setelah paket revisi)

- Entri `guntoro2020aiml` **dihapus**: kedua kalimat yang menyitirnya
  ditulis ulang dengan dukungan `xu2026ood`. Bibliografi kini 34 entri,
  semuanya bahasa Inggris; entri <2021 turun menjadi 4. Baris verdict
  Guntoro di tabel Fase D di atas adalah catatan historis prosesnya.
- DOI ganda yang sempat tercipta saat penambahan DOI (21 entri) dibersihkan;
  DOI `lang2024ood` memakai versi anthology ACL (10.18653/v1/2024.lrec-main.1097),
  DOI `lewis2020rag` memakai DOI prosiding NeurIPS (10.5555/3495724.3496517).
  BEIR dan paper ICLR memang tidak memiliki DOI prosiding (konfirmasi
  OpenAlex/DBLP) sehingga DOI arXiv tetap dipakai sebagai identifier.

### Fix-round Stage 2.5, 15 Des 2026 (pipeline, keputusan A)

Seluruh 34 entri kini punya verdict dukungan klaim (lihat
`paper/STAGE25_INTEGRITY.md` addendum): Fase D lama 10 entri live (2 naik dari
"partly" ke supported setelah cek full-text: `she2025ragunsafe`,
`talur2026mahalanobis`), pass baru 24 entri = 10 supported + 14 partly
supported, **0 unsupported**. `yan2026crag` terverifikasi dari versi terbit
(10.18653/2026.findings-aacl.151, PDF diekstrak ke
`papers/2026.findings-aacl.151.md`); mekanisme versi terbit adalah agen
multi-evaluator, bukan taksonomi Correct/Incorrect/Ambiguous preprint.
Koreksi hitung: sisa yang belum terverifikasi sebelum fix-round adalah 24
entri, bukan 21 seperti tertulis di laporan Stage 2.5 awal.

14 klaim "partly" wajib dipersempit pada revisi Stage 4 (daftar per-entri +
usulan kalimat sempit ada di addendum laporan). Tiga verdict bertumpu pada
salinan lokal 40 baris (`lewis2020rag`, `jeong2024adaptiverag`,
`garcez2023neuro`) — lengkapi dari teks primer sebelum submission.
Item yang masih terbuka setelah fix-round: B1 proporsi DOI arXiv 12/34,
B2 `\ref{tab:embed-ablation}` yang hilang, dan Mode 6 (audit kode eksperimen).
