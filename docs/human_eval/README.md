# Human Adequacy Evaluation

50 item terstratifikasi dari run Hybrid 449: 30 silabus (6 per prodi), 15 regulasi, 5 SOP.

## Rubrik (skala 1-5)

| Skor | Correctness | Completeness | Clarity |
|---|---|---|---|
| 5 | Seluruh fakta benar dan sesuai referensi | Semua bagian pertanyaan terjawab | Langsung, terstruktur, tanpa ambigu |
| 4 | Benar dengan detail kecil hilang | Satu detail kecil hilang | Jelas dengan sedikit redundansi |
| 3 | Sebagian benar, ada satu kesalahan | Setengah kebutuhan terjawab | Bisa dipahami tetapi berbelit |
| 2 | Banyak kesalahan faktual | Sebagian besar kebutuhan tidak terjawab | Membingungkan |
| 1 | Salah atau menyesatkan | Tidak menjawab | Tidak terbaca |

## Prosedur

1. Setiap item dinilai minimal dua penilai independen tanpa melihat skor penilai lain.
2. Isi `rater` dengan inisial penilai dan `notes` untuk alasan skor rendah.
3. Hitung kesepakatan antar-penilai (Cohen's kappa atau ICC) sebelum merata-ratakan.
4. Jangan mengubah `system_answer` atau `reference_answer`; kolom itu bukti.
