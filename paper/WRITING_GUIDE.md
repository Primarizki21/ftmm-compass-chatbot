# Panduan Penulisan Naskah `paper/`

Dokumen ini wajib dibaca sebelum menyentuh `paper/sections/`, `paper/main.tex`, atau `paper/refs.bib`.
Naskah adalah naskah **bahasa Inggris**; `reference.docx` adalah spesifikasi struktur yang mengikat.
Model retoris Introduction mengikuti Hwang & Utami (2024, *Education and Information Technologies*):
piramida terbalik, lima move, tanpa paragraf daftar-isi.

## 1. Aturan yang mengikat

1. **Bahasa.** Seluruh naskah Inggris. Tidak boleh campur bahasa di dalam satu berkas.
2. **Nama bagian** persis mengikuti template, dalam urutan ini: `Introduction`, `Related Works`, `Methods` (subbab `Material`, `Methodology`), `Result`, `Discussion`, `Conclusion`, `References`.
3. **Referensi.** Minimal 30 entri, dominan Inggris, APA (`apacite` + `apa.csl`). Maksimal lima entri berusia lebih dari lima tahun, dan hanya untuk metode utama atau metrik. Sitasi versi terbit (jurnal/prosiding) bila ada; preprint `arXiv` hanya untuk klaim yang belum punya versi peer-review, dan jumlahnya dijaga di bawah sepertiga total.
4. **Tabel dan gambar** bernomor (`Table N.`, `Figure N.`) dan dirujuk di badan teks. Nama caption diatur `\captionsetup` di `main.tex`; jangan menulis "Tabel"/"Gambar" di naskah.
5. **Sitasi** memakai `\citep{}` (parentetis) dan `\citet{}` (naratif). Satu klaim, satu sitasi pendukung.

## 2. Introduction — anatomi tujuh paragraf

Satu paragraf, satu pesan. Kalimat pertama paragraf menyatakan pesannya; paragraf berikutnya dibuka dengan konektor yang melanjutkan kata kunci paragraf sebelumnya (*In this context*, *A cheaper alternative*, *Safety is a second decision*, *In this paper*).

| # | Peran | Isi wajib | Dilarang |
|---|---|---|---|
| 1 | Topik besar | domain, institusi, skala korpus (369 mata kuliah, 5 prodi), dua jenis pengetahuan | angka performa |
| 2 | Masalah praktis | trade-off RAG vs CAG vs long context; satu arsitektur untuk semua beban kerja = salah spesifikasi; kanal juga menerima input non-akademik | klaim "novel" |
| 3 | Gap A (routing) | router LLM mahal; router aturan rapuh; alternatif non-autoregresif (prototipe, multi-cluster, OOD, Mahalanobis) belum dipakai sebagai titik keputusan tunggal dan belum diukur per stratum | menyebut ID eksperimen |
| 4 | Gap B (keamanan) | injection, biaya guardrail, RAG melemahkan guardrail, klasifikasi moderasi; evaluasi biasanya end-to-end sehingga penolakan tak bisa diatribusikan | angka ASR |
| 5 | Garis keturunan (2–5 kalimat) | satu kalimat per paper terdekat, ditutup satu kalimat posisi: apa yang belum dilakukan sistem lain | daftar paper tanpa posisi |
| 6 | "In this paper" | arsitektur, satu embedding bersama, satu panggilan keputusan dual-head, penolakan statis; nyatakan batas: Jev adalah dependensi implementasi, bukan kontribusi; sebutkan di mana desain ini kalah | klaim superioritas seragam |
| 7 | Kontribusi + RQ | tiga kontribusi bernomor, lalu empat research question bernomor berbentuk kalimat tanya | paragraf "sisa makalah disusun sebagai berikut" |

## 3. Aturan paragraf (berlaku semua bagian)

1. **Satu pesan per paragraf.** Uji dengan *reverse outlining*: tulis tesis bagian, lalu kalimat topik tiap paragraf; kalau kalimat topik tidak memetakan ke tesis, paragraf itu dihapus atau digabung.
2. **Kalimat pertama = pesan.** Jangan buka paragraf dengan latar yang tidak menambah klaim.
3. **Koneksi antar kalimat** harus salah satu dari: sebab, kontras, konsekuensi, penyempitan, contoh. Kalimat yang tidak punya relasi dihapus.
4. **Istilah stabil.** Satu konsep, satu istilah, di seluruh naskah (`route`, bukan bergantian `route`/`routing mode`/`intent`).
5. **Klaim tanpa bukti** diperlunak atau dihapus. Setiap klaim besar di Abstract/Introduction harus punya pasangan di tabel atau bagian hasil.

## 4. Related Works

Lima subbagian: retrieval/fusi/cache; chatbot akademik; routing dan OOD; guardrails; evaluasi. Ditutup subbagian **Research Gaps** berisi tiga celah yang eksplisit. Tugas bagian ini bukan merangkum paper, melainkan menunjukkan letak pekerjaan ini terhadap garis keturunan di Introduction.

## 5. Methods, Result, Discussion, Conclusion

1. **Methods** dibuka satu kalimat pengantar, lalu `Material` (dataset, jumlah, komposisi) dan `Methodology` (alur, flowchart, pseudocode bila perlu). Pseudocode ditulis dengan lingkungan `verbatim` di dalam grup `\small`, bukan paket `algorithm`: pandoc membuang isi `algorithmic`, sehingga versi docx akan kehilangan pseudocode. Gambar EDA komposisi korpus dihasilkan oleh `uv run python scripts/generate_eda_figure.py`.
2. **Result** memuat mekanisme eksperimen, EDA lebih dulu (komposisi korpus dan implikasinya bagi pembacaan metrik), lalu tabel perbandingan metode (wajib), tabel precision/recall/F1 per kelas bila tugasnya klasifikasi, confusion matrix sebagai gambar, dan tabel analisis benar/salah per contoh.
3. **Discussion** memuat insight, kekurangan hasil, dan paper lain yang bisa menutup kekurangan itu.
4. **Conclusion** memuat kesimpulan dan future work; tidak mengulang angka tabel satu per satu.

## 6. Larangan keras

1. **ID eksperimen dan nama run** (`exp-033`, `exp-047`, nama manifest) tidak boleh muncul di naskah. Tulis "the experiments reported in Section 4", "the first evaluation", atau "the safety evaluation".
2. **Path berkas lokal** (`src/...`, `docs/exp-...`) tidak boleh muncul di naskah.
3. **Angka performa di Introduction.** Introduction hanya boleh memuat fakta korpus (jumlah mata kuliah, jumlah butir, komposisi stratum).
4. **Paragraf peta makalah** ("the remainder of this paper is organised as follows").
5. **Kata pemasaran** tanpa ukuran: *novel*, *state-of-the-art*, *robust*, *seamless*, *significant* (kecuali signifikansi statistik yang diuji), *cutting-edge*.
6. **Klaim yang dibantah tabel sendiri**, misalnya "hybrid improves accuracy" ketika recall hybrid lebih rendah daripada pure retrieval.
7. **Sitasi yatim**: entri di `refs.bib` yang tidak pernah disitasi, atau sitasi yang hanya muncul sekali di Introduction lalu tidak dipakai lagi.

## 7. Jev dan dependensi komersial

Jev diperkenalkan sebagai *hosted non-autoregressive decision endpoint*, dengan catatan kaki URL. Naskah tidak boleh mengklaim arsitektur internalnya, tidak boleh menjadikannya kontribusi, dan seluruh angka harus diatribusikan ke perilaku endpoint yang diamati pada korpus evaluasi. Dasar konseptual keputusan non-autoregresif disitasi dari literatur klasifikasi/OOD, bukan dari dokumentasi vendor.

## 8. Verifikasi sebelum menyatakan selesai

```bash
cd paper && make pdf        # gagal nyata hanya bila ada baris berawalan "! "
cd paper && make docx       # ekspor APA + layout template
grep -nE 'exp-[0-9]{3}|Tabel|Gambar|Kata kunci' paper/sections/*.tex paper/main.tex   # harus kosong
```

Periksa juga: jumlah entri `refs.bib` ≥ 30, tidak ada `??` pada sitasi di PDF, dan setiap tabel/gambar dirujuk di teks.
