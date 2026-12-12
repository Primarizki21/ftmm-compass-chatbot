# Tata Cara Penulisan — Referensi Gaya untuk Naskah FTMM COMPASS

Panduan ini distilasi dari dua exemplar terbit + template resmi, untuk dipakai setiap
merevisi `paper/sections/*.tex`. Isi folder ini:

| Berkas | Peran |
|---|---|
| `Publication 1_Ika Qutsiati Utami.pdf` / `.md` | Hwang & Utami (2024), *Education and Information Technologies* (Springer), 29 hal. — Introduction tersedia sebagai model piramida terbalik di `paper/WRITING_GUIDE.md` |
| `SOCIOM_1.pdf` / `.md` | Hwang & Utami (2026), *IEEE Transactions on Learning Technologies* 19, 15 hal. — struktur Results per-RQ |
| `../reference.docx` | Template mengikat FTMM: urutan section, Methods (Material+Methodology), Result (EDA → comparison table → confusion matrix → correct/wrong analysis), Discussion, Conclusion, References APA ≥30 |
| `../WRITING_GUIDE.md` | Aturan mengikat repo (bahasa Inggris, anatomi Introduction, larangan exp-ID/path lokal) — bila bertentangan dengan panduan ini, `WRITING_GUIDE.md` menang |

PDF di folder ini gitignored (`*.pdf`); MD ekstraksi yang di-track. Jangan membaca
PDF mentah ke konteks — baca MD dengan rentang baris sempit.

## 1. Anatomi umum (dari dua exemplar)

1. **Abstract satu alur**: konteks domain → celah (`However, ... remains unexplored`)
   → `This study/paper proposes/develops ...` → cara evaluasi → angka kunci →
   implikasi satu kalimat. Hwang: relevancy 0.818/1.0; SocioMathLLM: precision 0.906,
   recall 0.943, F1 0.925 dinyatakan eksplisit di abstract.
2. **Introduction piramida terbalik**: masalah umum → masalah khusus+urgensi →
   posisi terhadap penelitian terdahulu → celah → "In this paper" (lihat
   `WRITING_GUIDE.md` §2 untuk anatomi tujuh paragraf FTMM).
3. **Results per-pertanyaan/per-evaluasi**: SocioMathLLM membagi Result per RQ
   ("RQ2. What are the Results of Automatic Evaluation, ..."); Hwang per jenis
   evaluasi (5.1 Automatic evaluation, dst.). FTMM mengikuti template: mekanisme
   eksperimen → EDA → tabel komparasi metode → confusion matrix → analisis
   benar/salah per contoh.
4. **Conclusion sebagai daftar temuan bernomor** `(1) (2) (3) (4)` lalu future work
   (pola Hwang §6). FTMM: simpulan tanpa mengulang semua angka tabel.

## 2. Diksi & kalimat (terukur dari dua exemplar)

| Pola | Frekuensi teramati | Aturan pakai di FTMM |
|---|---|---|
| `However` membuka kalimat kontras | 14 & 12 kemunculan | Kontras saja; maks 1 per paragraf |
| `Furthermore` / `Moreover` / `In addition` | 10/7/11 & 14/7/17 | Penanda enumerasi bukti; jangan berantai di paragraf berurutan (anti-cliché, skill academic-paraphrasing) |
| `This study` / `in this study` | 11–18 | Subjek metode; hindari `the present study`/`this research` bergantian (istilah stabil) |
| `may`, `tends to`, `suggests that`, `indicates that` | `may` 3 & 36; hedge lain 1–6 | Hedging untuk interpretasi & keterbatasan; angka hasil tidak di-hedge |
| `First, Second, In addition` enumerasi | pola tetap | Urutan bukti; cocok dengan daftar temuan Conclusion |
| Panjang kalimat | rata-rata ~21 kata, median 17–20 | Target 15–25 kata; variasikan panjang, hindari triad paralel mekanis |
| Tense | Methods/Results lampau (*was employed*, *showed*); interpretasi kini (*indicates*) | Konsisten per fungsi kalimat |

Kalimat hasil mengikuti pola Hwang: rujukan tabel dulu → angka → interpretasi
("`It means that ...`"). Contoh struktur, bukan untuk disalin:
*The results … achieved an average score of X out of 1.0, indicating …*

## 3. Tabel & gambar

1. Setiap tabel/gambar dirujuk di badan teks sebelum muncul; caption
   `Table N.` / `Figure N.` diatur `\captionsetup` di `main.tex` (jangan tulis
   "Tabel"/"Gambar" di naskah).
2. Wajib template: tabel *comparison method* (P/R/F1 per kelas bila klasifikasi),
   confusion matrix sebagai gambar, tabel analisis benar/salah per contoh.
3. Tabel kriteria berkolom *Reference* adalah pola Hwang (Table 4: Category,
   Criteria, Reference, Description) — pakai untuk rubrik/metrik FTMM bila tabel
   sejenis dibuat.
4. Format penomoran mengikuti template FTMM (angka Arab), bukan exemplar
   (IEEE romawi `TABLE I` tidak diadopsi).

## 4. Referensi

- Format APA (`apacite` + `apa.csl`), minimal 30, dominan Inggris.
- Usahakan 3–5 tahun terakhir; maksimal 5 entri melebihi rentang itu, hanya
  untuk metode/metrik utama (`WRITING_GUIDE.md` §1).
- Verifikasi mengikuti skill `research-source-verification`: metadata
  (judul/penulis/tahun/venue/DOI) **dan** dukungan klaim dinilai terpisah;
  sitasi yatim = cacat.
- Preprint dibatasi < sepertiga total; sitasi versi terbit bila ada.

## 5. Keputusan yang mengikat panduan ini

- **Human evaluation (keputusan Q2, 12 Des 2026): opsi A — skip formal.**
  Norma exemplar adalah ~10 evaluator + interrater reliability (Hwang: *"ten
  evaluators"*; SocioMathLLM: tabel *interrater reliability scores*), jauh di
  atas rencana 2 rater internal. Karena klaim FTMM adalah retrieval/routing/
  safety (generator = renderer tetap), limitation "no human evaluation" tetap
  ditulis jujur dan semantic similarity diperkuat dengan embedding kedua
  (model: `qwen3-embedding:0.6b`, 1024d — keputusan Q6, 12 Des 2026).
  Jangan mengklaim adequacy jawaban manusia dari rating author.
- **Paraphrase (Q3): seluruh naskah diaudit.** Audit Inggris menyeluruh per
  paragraf dengan panduan ini: satu pesan per paragraf, kalimat pertama =
  pesan, istilah stabil, angka/sitasi/istilah baku verbatim (skill
  `academic-paraphrasing`); lalu reverse-outline per section (skill
  `research-paper-writing`).
- **Target (Q1/Q4): jurnal/conference, format mengikuti `paper/reference.docx`.**
  Venue **tidak dikunci dulu**; fokus penyesuaian adalah template tersebut.
  Venue spesifik + batas kata/halaman menyusul dari konsultasi dospem.

## 6. Checklist sebelum menyatakan revisi selesai

Ikuti `paper/WRITING_GUIDE.md` §8, ditambah:

```bash
cd paper && make pdf        # fatal hanya baris berawalan "! "
cd paper && make docx
grep -nE 'exp-[0-9]{3}|Tabel|Gambar|Kata kunci' paper/sections/*.tex paper/main.tex   # harus kosong
```

Plus: claim-evidence map untuk Abstract/Introduction (setiap klaim besar
→ tabel/bagian hasil), audit pre-submission
(Blocker/Warning/Needs Author Confirmation), dan self-review adversarial
lima dimensi dari skill `research-paper-writing/references/paper-review.md`.
