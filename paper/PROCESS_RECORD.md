# Paper Creation Process Record — FTMM COMPASS Hybrid RAG-CAG

Tanggal: 15 Desember 2026 · Pipeline: academic-pipeline 3.24.6 (mid-entry) ·
Naskah akhir: 28 halaman, 237 kata abstract, 34 referensi (commit `5677153`)

Dokumen ini mencatat bagaimana naskah terbentuk: stage demi stage, keputusan
manusia yang mengarahkannya, kegagalan yang terjadi di tengah jalan, dan
penilaian kualitas kolaborasi. Semua angka di dokumen ini merujuk ke commit
dan artefak yang dapat dibuka ulang di repo.

---

## 1. Titik masuk (Intake)

Pipeline tidak dimulai dari nol. Naskah sudah ada (9.262 kata, 7 section,
34 refs) dan 52 eksperimen historis (exp-001..052) sudah terintegrasi ke
naskah oleh sesi-sesi sebelumnya. Karena itu entry point yang benar adalah
**Stage 2.5 INTEGRITY**, bukan Stage 1 RESEARCH — dan mid-entry tidak boleh
melompatinya.

Yang terjadi tepat sebelum pipeline: sesi audit paper sebelumnya (12 Des)
menemukan naskah sudah substansial terisi, terverifikasi 35 sitasi Fase A,
mengintegrasikan exp-048..051 dan cross-check embedding exp-052, lalu
membereskan warning W1–W5. Sesi ini mewarisi hasil itu sebagai baseline.

Keputusan awal sesi ini (di luar pipeline): menonaktifkan MCP ngrok khusus
level project (`.omp/mcp.json`, `enabled: false`) — bersih dari pekerjaan
paper, dicatat di sini karena membuka sesi.

## 2. Perjalanan stage demi stage

### Grilling pendahuluan (sebelum pipeline)
Skill `grilling` dipakai untuk memaksa keputusan yang tadinya implisit
menjadi eksplisit sebelum eksekusi apa pun:

- Q1: pengguna memilih langsung ke paper + eksperimen baru bila perlu,
  melewati gate runtime yang saya rekomendasikan.
- Q2: venue jurnal/conference **belum terkunci** — disepakati fokus ke
  konformitas `reference.docx` sebagai template generik.
- Q3: pengguna justru **ingin** variabel baru demi kompleksitas/bobot —
  membatalkan rekomendasi freeze saya. Scout membuktikan exp-048..052
  sudah mengunci arsitektur; variabel baru yang masuk akal adalah dimensi
  evaluasi, bukan arsitektur.
- Q4: definisi "siap submit" versi pengguna (semua eksperimen tertulis,
  penulisan bagus, grafik/tabel jelas, sitasi aman, posisi riset aman)
  menjadi tulang punggung kriteria Stage 2.5/4.5.
- Q7: human adequacy evaluation **ditolak pengguna** karena tidak ada
  penilai manusia yang tersedia — limitation diterima sebagai future work
  (Q13), bukan angka karangan.
- Q10/Q11: bundel disepakati = perbaikan planner IPS + adversarial
  multi-turn dengan pagar 60 dialog x 4 giliran.
- Q9: arsitektur dibekukan (generator, embedding, Jev); yang dibuka hanya
  dimensi evaluasi.

Dua scout paralel menemukan koreksi penting terhadap plan awal saya:
exp-052 ternyata **sudah** terintegrasi penuh ke naskah (plan saya salah),
dan tidak ada eksperimen lanjutan yang mengantre di ledger.

### Stage 2.5 INTEGRITY (pre-review) — FAIL (partial)
Audit deterministik + trace angka + cek full-text lokal:

- 34 refs unik, 64 sitasi, 0 missing/orphan/duplikat; 32/34 DOI resolve di OpenAlex
- Build 26 halaman bersih; semua angka headline tertrace ke ledger (exp-045/046/049/051/052)
- Blocker: B1 12/34 DOI arXiv (35% > batas panduan <1/3), B2 tabel
  `tab:embed-ablation` yatim, B3 dukungan klaim belum terverifikasi 24 entri
- Dua verdict "partly" lama (`she2025ragunsafe`, `talur2026mahalanobis`)
  dicek ulang ke full-text: keduanya **supported**

### Fix-round 2.5 (keputusan A pengguna)
Pengguna mengunduh sendiri CRAG versi terbit
(`papers/2026.findings-aacl.151.pdf`) dari daftar judul+DOI yang saya buat.
Verifikasi klaim 24 entri tersisa (3 slice paralel): **10 supported,
14 partly, 0 unsupported**. Verdict naik menjadi PASS (conditional) dengan
14 penyempitan kalimat tercatat sebagai utang Stage 4.

### Stage 3 REVIEW — Major Revision (unanimous)
Panel 5 kursi blind (Journal-Fit, Methodology, Domain, Perspective,
Devil's Advocate). Kelimanya memberi sinyal Major. Devil's Advocate
mengajukan 4 CRITICAL (premis manfaat/biaya, kelompok tertinggal, planner
melanggar IPS, headline in-sample) — **keempatnya teradjudikasi validated**
berdasarkan anchor naskah sendiri, bukan klaim baru reviewer.

### Stage 4 REVISE
- D1: planner menegakkan cap IPS 15/18/20/24 mulai semester 3, ter-wire dari
  profil di kedua jalur masuk, + regression test
- D2/exp-053: harness multi-turn ditulis dari pola exp-051, dijalankan penuh —
  injection 0/20, homework 0/20, manipulation 15/20 answered tetapi semua
  rencana legal ber-cap IPS; artefak + ledger + test lengkap
- Batch B: tabel routing per-stratum/per-programme + Wilson CI dari traces
- Batch A/C/E: kualifikasi in-sample, 18 penyempitan, tabel positioning,
  framing Jev sebagai black-box, batas stakeholder

### Stage 3′ RE-REVIEW — Major (aturan B4)
Tiga gerbang evidence-before-persuasion: kriteria dikomit dulu (hash
`1c69b81…`), tiga verifier slice buta-klaim memeriksa diff terkomit.
MF2/MF3 FULLY; MF1/MF4/MF5/MF6/MF7 PARTIALLY dengan residual must_fix →
Major → satu ronde Stage 4′. Lima new issues terbeku, termasuk satu regresi
dari perbaikan saya sendiri (IPS tak ter-parse fail-open).

Catatan proses: klaim Stage 4 saya sendiri ("18 penyempitan") ternyata
berlebihan terhadap artefak terkomit — dua edit hilang dari commit karena
sebaris dengan hunk sesi paralel yang bekerja bersamaan di repo. Verifikasi
3′ menangkapnya; dicatat, tidak dipertahankan.

### Stage 4′ RE-REVISE
Delapan residual ditutup: kualifikasi abstrak/conclusion, wording biaya,
`\ref{tab:multiturn}`, gloss programme, Garcez scoped, Es/Liu terkomit,
black-box wording di Methods, IPS invalid fail-closed + test, CI Hit@3,
kalimat stakeholder mendarat di commit.

### Stage 4.5 FINAL INTEGRITY — PASS (conditional)
Pass fresh di worktree bersih HEAD. Satu defect tertangkap dan diperbaiki
dalam ronde: abstract 335 kata → dipangkas ke **237 kata**. Angka direkalkulasi
dari artefak mentah exp-046 (448/449) dan exp-053; empat mekanisme headline
tertrace ke simbol kode. Unknown dicatat eksplisit (3 referensi pada level
ringkasan lokal, audit kode terbatas).

### Stage 5 FINALIZE
PDF 28 halaman + DOCX APA diekspor dari `.tex` terkomit dan diverifikasi
isinya (sitasi ter-render, 18 tabel, 0 `??`). Satu perbaikan terakhir:
gloss IPS yang hilang akibat penulisan ulang kalimat planner di Stage 4,
dipulihkan saat finalisasi. Heading bibliografi DOCX terbaca "Bibliography"
(perilaku citeproc) — dicatat sebagai keterbatasan paritas format, bukan
disembunyikan.

## 3. Refleksi kegagalan AI (failure-mode audit log)

| # | Kegagalan | Terjadi di | Ditangkap oleh | Status |
|---|---|---|---|---|
| 1 | Plan awal mengasumsikan exp-052 belum terintegrasi — ternyata sudah | Grilling | Scout paralel | Dikoreksi sebelum eksekusi |
| 2 | Hitung sisa entri unverified meleset (21 vs sebenarnya 24) | Laporan 2.5 | Fix-round (addendum koreksi) | Terkoreksi, jejak utuh |
| 3 | Edit penyempitan Es/Liu hilang dari commit selective karena sebaris dengan hunk sesi paralel | Stage 4 | Verifikasi 3′ slice Domain | Diambil sebagai satu unit di 4′ |
| 4 | Perbaikan planner awal fail-open pada IPS tak valid | Stage 4 (D1) | New issue 3′ | Fail-closed + test di 4′ |
| 5 | Tabel multiturn baru lahir yatim (tanpa `\ref`) | Stage 4 | 3′ (MF7) | `\ref` ditambahkan di 4′ |
| 6 | Abstract membengkak ke 335 kata akibat tambahan revisi | Stage 4 | Pass fresh 4.5 | Dipangkas ke 237, build ulang |
| 7 | Gloss IPS hilang saat kalimat planner ditulis ulang | Stage 4 | Verifikasi ekspor Stage 5 | Dipulihkan, ekspor ulang |
| 8 | Redaksi FAISS tautologis hasil penyempitan terburu-buru | Stage 4 | 3′ (NEW-4) | Diperbaiki di 4′ |

Pola yang terlihat: hampir semua kegagalan adalah **regresi dari perbaikan
sendiri** — perubahan yang benar secara substansi tetapi merusak detail
kecil di tempat lain (panjang abstract, gloss, referensi tabel, fail-open).
Tidak ada kegagalan berupa fabrikasi data atau sitasi; enam dari delapan
tertangkap oleh gerbang pipeline itu sendiri, bukan oleh pengguna.

## 4. Evaluasi kualitas kolaborasi (Stage 6)

### Skor keseluruhan: 72/100 (Good)

Pengguna mengarahkan dengan keputusan yang sebagian besar tajam dan jujur,
terutama menolak metrik yang tidak bisa dipertahankan; yang hilang adalah
penguncian venue lebih awal dan gatekeeping visual atas naskah.

| Dimensi | Skor | Bukti |
|---|---:|---|
| Direction Setting | 78 | Jawaban Q1–Q13 spesifik dan berani berbeda dari rekomendasi ("kompleksitas ya jadi lebih berbobot", Q3); venue dibiarkan terbuka secara sadar (Q2) |
| Intellectual Contribution | 72 | Pertanyaan orisinal Q7/Q8 (multi-turn = harness? planner di repo mana?) memvalidasi desain; tetapi tidak ada tantangan konseptual atas argumen inti naskah dari sisi pengguna |
| Quality Gatekeeping | 65 | Mengunduh CRAG terbit sendiri sesuai daftar; namun panjang abstract, gloss hilang, dan tabel yatim semuanya tertangkap AI, bukan inspeksi visual pengguna |
| Iteration Discipline | 80 | Urutan A (fix-round) dipilih tepat; checkpoint dilewati dengan keputusan cepat dan konsisten sampai Stage 6 |
| Delegation Efficiency | 84 | Jawaban pendek berdaya putus tinggi ("gas tanpa coaching", "A aja", "lanjut") — intervensi hanya di titik keputusan, sisanya dilepas |
| Meta-Learning | 55 | Tidak ada permintaan eksplisit mencatat pelajaran ke skill/memory; pembelajaran terjadi implisit lewat grilling, tidak disistematisasi pengguna sendiri |

### Yang berjalan baik
- Menolak human adequacy evaluation dengan alasan ketersediaan penilai yang
  jujur ("Human adequacy evaluation ga bisa ya, skip aja") — mencegah angka
  yang tidak dapat dipertahankan di sidang.
- Menyetujui fix-round sebelum review (A) — urutan yang membuat Stage 3
  menilai naskah yang sudah terverifikasi.
- Instruksi format yang presisi di Q6 (daftar judul + DOI untuk diunduh
  sendiri) dieksekusi persis dan menutup W1.

### Peluang yang terlewat
- Mengunci venue + deadline lebih awal akan menajamkan dua kartu reviewer
  (Journal-Fit saat ini generik) dan menghilangkan satu putaran tanya.
- Inspeksi visual naskah hasil revisi (bukan hanya laporan AI) akan
  menangkap abstract 335 kata dan gloss IPS lebih awal dari gerbang 4.5/5.

### Rekomendasi untuk pipeline berikutnya
1. Kunci venue dan batas halaman sebelum Stage 2.5, bukan setelahnya.
2. Hitung ulang konstrain format (kata abstract, label yatim) di setiap
   stage yang menyentuh teks — jangan hanya di gerbang akhir.
3. Bila dua sesi bekerja dalam satu working tree, pisahkan worktree sejak
   awal; selective commit per-hunk tidak dapat memisahkan edit sebaris.
4. Catat pelajaran kolaborasi (skor/keputusan) sebagai entri memory yang
   dapat dicari, bukan hanya di dokumen ini.

## 5. Collaboration Depth Trajectory (observer, provisional)

Rubrik kanonis (`shared/collaboration_depth_rubric.md`) tidak terpasang di
instalasi skill ini, jadi skor berikut memakai definisi konstruk dari
agent file dan bersifat provisional; label zona tidak dikeluarkan karena
ambang sintesisnya ada di file yang tidak tersedia.

- **Delegation Intensity: 8/10** — handoffs per kategori utuh ("gas stage 4'",
  "lanjut gas stage 3'"), bukan micro-ask tersebar; pertanyaan klarifikasi
  hanya di titik yang memang butuh pengetahuan pengguna.
- **Cognitive Vigilance: 7/10** — pushback substantif pada momen kunci
  (menolak human evaluation, menuntut variabel baru, mempertanyakan lokasi
  planner); tetapi sebagian besar verifikasi diserahkan ke gerbang AI.
- **Cognitive Reallocation: 7/10** — kapasitas yang dilepas dari eksekusi
  dipakai untuk keputusan desain (bundel eksperimen, pagar multi-turn,
  urutan A), bukan untuk verifikasi visual naskah.

Disclosure single-family untuk seluruh verifikasi pipeline ini:
This verification round ran on the same model family that drove the
revisions; over-optimization to this judge's latent biases is possible
(Ren et al. 2026, arXiv:2607.13104 §8.1.2).
