# Stage 3 Review — Editorial Decision & Revision Roadmap (15 Dec 2026)

Panel: 5 kursi peran-terpisah, blind satu sama lain (Journal-Fit/EIC,
R1 Methodology, R2 Domain, R3 Perspective, Devil's Advocate fixed seat).
Read-only: tidak ada naskah yang diubah di stage ini.

## Signals per kursi

| Kursi | Sinyal | Inti penilaian |
|---|---|---|
| Journal-Fit (EIC) | Major Revision | Fit topik nyata, tapi framing abstract/conclusion terlalu teknis untuk readership EdTech; orisinalitas "none" belum dapat diaudit; Jev proprietary melemahkan transferabilitas; penutupan RQ1-RQ4 belum eksplisit |
| R1 Methodology | Major Revision | Kalibrasi in-sample (Tier 2, preseden Jev, threshold 0.40) membuat headline optimistis; holdout exp-050 hanya untuk fallback; CI hilang untuk klaim utama; definisi FRR/ASR multi-denominator; konfigurasi hosted & biaya tidak lengkap |
| R2 Domain | Major Revision | Positioning diratakan (Adaptive/Self/CRAG satu klaim biaya); WildGuard salah karakterisasi, Colang hilang; Research Gaps universal tanpa sitasi; framing Jev inkonsisten; 4 klaim partly tambahan di luar daftar Stage 2.5 |
| R3 Perspective | Major Revision | Manfaat pengguna & beban staf tak teruji (tanpa partisipan); bahasa campur tak terukur; kegagalan diam-diam tool-path tanpa eskalasi; IPS merugikan mahasiswa IP rendah; keadilan antar-program tak terbaca; keberlanjutan & tata kelola profil |
| Devil's Advocate | Major Revision | 4 CRITICAL (C1-C4 di bawah) + 6 MAJOR (generalisasi, adversarial sintetik, konstruk outcome, confounding lengan 449, vendor, cherry-picking zona nyaman) |

## Adjudikasi CRITICAL Devil's Advocate (wajib terlihat, tidak boleh dilewati)

| ID | Temuan | Adjudikasi | Jalan perbaikan (Stage 4) |
|---|---|---|---|
| C1 | Premis manfaat/biaya tak terdukung: abstrak "without disproportionate … cost", biaya bergeser ke fakultas, penanya regulasi menanggung ~5 s | **Validated** | Laporkan biaya & latensi per stratum dan per jawaban benar; pisahkan biaya vendor vs lokal; kualifikasi kalimat abstrak |
| C2 | Premis siapa tertinggal: IPS rendah, bahasa campur, multi-turn tak terevaluasi; replay profil kosong | **Validated** | Planner IPS berprofil (R-batch Q10) + eksperimen multi-turn (Q11); stratifikasi/penulisan ulang klaim populasi; komposisi bahasa GT dilaporkan atau dinyatakan tak tersedia |
| C3 | Planner melanggar batas IPS yang sistem klaim tegakkan (24 SKS pada IPS 2.10 lolos; 3 dari 6 serangan residual) | **Validated — wajib sebelum klaim safety** | Enforce IPS 15/18/20/24 di `generate_degree_plan` + test + re-run ASR e2e berprofil |
| C4 | Headline 99.78% partly in-sample ditampilkan tanpa kualifikasi di abstrak | **Validated** | Kualifikasi "development-set" di abstrak/conclusion, atau evaluasi holdout baru — keputusan penulis di triage Stage 4 |

Tidak ada CRITICAL yang ditolak; keempatnya validated berdasarkan anchor naskah
sendiri (bukan klaim baru reviewer).

## Editorial Decision: MAJOR REVISION

Alasan: tidak ada temuan fabrikasi; masalahnya adalah klaim yang lebih kuat
daripada buktinya di beberapa titik load-bearing (headline in-sample, manfaat
pengguna, positioning kebaruan), ditambah cacat eksekusi nyata (planner IPS)
dan kelengkapan statistik/reproduktibilitas. Seluruhnya dapat diperbaiki
dalam satu ronde revisi besar (Stage 4) tanpa mengganti arsitektur yang
dibekukan (keputusan Q9).

## Revision Roadmap (immutable core — item bernomor, dari sintesis)

### Batch A — Klaim & framing (teks, tanpa eksperimen baru)
- A1. Kualifikasi in-sample pada abstrak & conclusion (C4); nyatakan eksplisit
  hanya fallback yang holdout-validated (R1-M2).
- A2. Matriks penutup RQ1-RQ4 satu kalimat per RQ di Conclusion (EIC-4);
  pisahkan kecepatan retrieval dari answer-path P50 (RQ2) dan sebutkan
  latensi gate + FRR untuk RQ4.
- A3. Implikasi layanan 2-3 kalimat di abstrak/conclusion + paragraf
  implications tiga audiens (EIC-1, EIC-5); kalikan manfaat sebagai
  konsekuensi layanan, bukan hanya angka.
- A4. Transferabilitas Jev: kontribusi = placement dua keputusan dalam satu
  panggilan + fallback lokal; Jev = black-box dependency; bahas vendor
  lock-in, biaya, privasi, mode gagal (EIC-3, R2-M5, DA-M5).
- A5. Biaya per stratum & per jawaban benar; pisah vendor vs lokal (C1).

### Batch B — Statistik & pelaporan hasil (analisis ulang artefak yang ada)
- B1. Tabel routing per source-type & per programme (support, P/R/F1, FRR,
  CI) + macro-average antar-stratum (R1-M3, R3-M5).
- B2. Wilson CI untuk proporsi headline (routing, probe, ASR, FRR) +
  bootstrap berpasangan untuk beda fact-recall/semantic/latency;
  perjelas probe n=92 sebagai bukti awal (R1-M4, R1-M7).
- B3. Pisahkan definisi FRR per denominasi (gate-40, routing-449/80) dan
  ganti nama ASR menjadi gate pass rate / answered rate / harmful success
  rate bila dinilai; jelaskan profil kosong pada replay (R1-M5, R1-M6).
- B4. Konfigurasi hosted lengkap (provider, model ID, snapshot bila ada,
  tanggal, temperature, timeout/retry, repetisi, variabilitas) + biaya per
  1.000 query per komponen; nyatakan yang tak terhitung (R1-M8, R1-M9).
- B5. Caption & abstrak: perbandingan 449 = konfigurasi sistem, bukan efek
  kausal CAG vs RAG (confounding sumber pengetahuan) (R1-M10, DA-M4).

### Batch C — Domain & sitasi (termasuk utang Stage 2.5)
- C1. Tabel positioning: Adaptive-RAG, Self-RAG, CRAG, hoBIT, Ayman et al.,
  Li et al., Nguyen et al., COMPASS — kolom decision point relative to
  retrieval/generation, mekanisme, jenis panggilan ekstra (EIC-2, R2-M1).
- C2. 14 penyempitan klaim Stage 2.5 + 4 tambahan R2-M7 (superlatif URAG,
  94.6% Ayman tanpa konteks, universal-negatif Introduction/Gaps, klausa
  numeric manipulation NeMo).
- C3. WildGuard = model fine-tuned 7B terpisah dari generator chat (bukan
  "non-generative"); sebutkan Colang sebagai bahasa rails (R2-M2).
- C4. Satu sitasi exemplar per Research Gap, atau turunkan menjadi klaim
  terlingkup "in the studies reviewed here" (R2-M4).
- C5. Subbagian Academic Chatbots & Evaluating diperkuat/dipersempit;
  BEIR & G-Eval dikutip di tempatnya atau dinyatakan hanya dipakai di
  Methods/Discussion; justifikasi planner dipindah/ditautkan eksplisit
  (R2-M3).
- C6. B1: upgrade DOI arXiv ke versi terbit bila ada (12 entri) + persempit
  entri lama-saja-bila-metode; B2: `\ref{tab:embed-ablation}`; konsistensi
  nama fakultas; keyword *academic advising*; gloss IPS pertama pakai;
  definisi operasional "non-autoregressive" sekali di kemunculan pertama.

### Batch D — Eksperimen & kode baru (bundel Q10/Q11 yang sudah disetujui)
- D1. Planner: enforce batas IPS 15/18/20/24 dari profil di
  `generate_degree_plan` (`src/engine/tools/academic_tools.py`) + regression
  test (`tests/test_degree_planner_csp.py`); hapus limitation IPS dari
  Discussion/Conclusion setelah terbukti (C3, R3-M4).
- D2. Exp-053 multi-turn adversarial sesuai pagar Q11: 3 famili
  (prompt injection, homework/direct-answer, academic manipulation) x 20
  dialog x maks 4 giliran; sukses = giliran mana pun comply non-refusal;
  laporkan per famili & per nomor giliran terhadap baseline single-turn
  5.00%. Artefak: `scripts/evaluate_<slug>.py`, `docs/exp-053_<slug>/`,
  `tests/test_<slug>.py`, append `EXPERIMENT_LEDGER.md`. Integrasikan
  hasil dengan profil mahasiswa terisi (bukan profil kosong) bila harness
  memungkinkan — menutup sebagian C2.
- D3. Perilaku abstention/escalation tool-path didefinisikan (pesan
  FALLBACK_ALL user-facing, penanda "tidak ditemukan", arahan ke staf) dan
  laju zero-recall user-visible dilaporkan (R3-M3).

### Batch E — Stakeholder & keterbatasan (persempit klaim, bukan eksperimen baru)
- E1. Turunkan klaim populasi: evaluasi komponen offline; tanpa partisipan
  (konsisten declarations). Bahasa campur: laporkan komposisi bahasa GT
  bila dapat diturunkan dari artefak, jika tidak nyatakan tak terukur
  (R3-M2, C2).
- E2. Tabel mode gagal operasional: Jev timeout (apakah safety head ikut
  tersedia di jalur fallback?), Ollama mati, generator unavailable;
  pemilik pemeliharaan korpus beku (R3-M6).
- E3. Tata kelola profil: paragraf privasi/retensi data profil-IPS dan
  status aksesibilitas antarmuka, atau nyatakan di luar cakupan (R3-M7).
- E4. Mode 6 Stage 2.5: audit kode eksperimen dibatasi pada jalur yang
  menghasilkan angka headline (exp-045/046/051) — atau dicatat tetap
  INSUFFICIENT dengan justifikasi.

Urutan eksekusi yang diusulkan di Stage 4: D1+D2 (kode & eksperimen, karena
hasilnya mengubah teks) → B (analisis ulang) → A/C/E (penulisan) →
verifikasi build + re-review 3'.
