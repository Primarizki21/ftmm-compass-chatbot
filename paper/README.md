# Paper & Laporan (LaTeX)

Sumber tunggal naskah ada di `.tex`. `out/laporan.docx` hanya artefak ekspor — jangan diedit manual.

## Setup (sekali, tanpa root)

```bash
# tectonic: kompiler TeX satu binary (~19 MB), unduh bundle otomatis saat compile pertama
curl -fsSL -o /tmp/tt.tar.gz https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.15.0/tectonic-0.15.0-x86_64-unknown-linux-musl.tar.gz
tar xzf /tmp/tt.tar.gz -C ~/.local/bin

# pandoc: hanya untuk ekspor .docx
sudo apt install pandoc   # atau unduh static build dari github.com/jgm/pandoc/releases
```

## Perintah

```bash
make pdf     # tectonic -X compile main.tex  -> main.pdf (warm ~3 s)
make docx    # -> out/laporan.docx (APA via apa.csl, layout dasar dari template Word)
make clean
```

`make pdf` mencetak `TeX rerun seems needed, but stopping at 6 passes` — ini quirk tectonic + bibtex, PDF tetap benar. Yang fatal hanya baris berawalan `! `.

## Struktur

```
main.tex          preamble + \input per bab. Jangan taruh konten di sini.
sections/NN-*.tex satu file per bab; diff kecil, aman diedit paralel.
refs.bib          BibTeX, urutan bebas.
apa.csl           gaya APA untuk ekspor docx (pandoc --citeproc).
figures/          gambar vektor .pdf dari matplotlib.
```

## Dasar LaTeX

| Kebutuhan | Sintaks |
|---|---|
| Bab / subbab | `\section{...}` / `\subsection{...}` |
| Tebal / miring / monospace | `\textbf{}` / `\textit{}` / `\texttt{}` |
| Daftar | `\begin{itemize}\item ...\end{itemize}` (atau `enumerate`) |
| Sitasi | `\citep{kunci}` → (Devlin et al., 2019), `\citet{kunci}` → Devlin et al. (2019) |
| Rujukan | `\ref{label}` |
| Gambar | `\begin{figure}\centering\includegraphics[width=.8\linewidth]{x}\caption{...}\label{fig:x}\end{figure}` |
| Tabel | `\begin{table}\centering\caption{...}\label{tab:x}\begin{tabular}{lcc}\toprule ... \bottomrule\end{tabular}\end{table}` |
| Rumus inline / display | `$F_1 = 2PR/(P+R)$` / `\[ ... \]` |
| Footnote | `\footnote{...}` |
| URL | `\url{https://...}` |

## Karakter yang WAJIB di-escape

`%` → `\%`, `&` → `\&`, `_` → `\_`, `#` → `\#`, `$` → `\$`, `{`/`}` → `\{`/`\}`, `\` → `\textbackslash{}`.

Bahaya senyap: `P naik 25%` membuat sisa baris jadi komentar dan hilang dari PDF. Selalu cek PDF, bukan hanya "compile sukses".

## Menambah referensi

1. Tambah entri BibTeX di `refs.bib` (author, title, year, journal/booktitle, doi).
2. Sitasi dengan `\citep{kunci}`.
3. `make pdf` — biber/bibtex otomatis dijalankan tectonic.

Untuk submisi Word: `make docx` memakai `--citeproc --csl=apa.csl`, jadi sitasi yang sama dirender APA juga di `.docx`.

## Batas ekspor docx

Pandoc memakai `reference.docx`, yaitu `Format_Tugas_Laporan_NLP.docx` yang sudah dilengkapi style tabel bawaan Pandoc. Tanpa style itu, tabel `tabular` runtuh menjadi satu kolom sempit saat dibuka di Word/LibreOffice. Font tema Calibri tetap **tidak** ikut (theme font dibuang pandoc) dan heading memakai style pandoc. Setelah pandoc, `fix_docx_tables.py` menambahkan `keepNext` dan `cantSplit` agar tabel tidak terpotong antar halaman, lalu menomori caption `Tabel N.` dan `Gambar N.` yang tidak diberi nomor oleh Pandoc. Tabel yang lebih tinggi dari satu halaman tetap akan terpotong; itu batas Word, bukan bug ekspor.

`reference.docx` adalah artefak build, bukan sumber naskah. Jika template fakultas berubah, buat ulang dengan menyalin `Format_Tugas_Laporan_NLP.docx` lalu mengganti `word/styles.xml` dengan style dari dokumen Pandoc default yang memiliki style `Table`, atau minta agent memperbaruinya.

## Gambar

```python
import matplotlib.pyplot as plt
fig.savefig("figures/confusion.pdf", bbox_inches="tight")   # vektor, bukan PNG
```

Gambar arsitektur memakai sumber standalone TikZ `figures/arsitektur.tex`; PNG 300 DPI dipakai agar ikut terekspor ke DOCX.

```bash
cd paper
tectonic -X compile figures/arsitektur.tex
pdftoppm -png -r 300 -singlefile figures/arsitektur.pdf figures/arsitektur
```
