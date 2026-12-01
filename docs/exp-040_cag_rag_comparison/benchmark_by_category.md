# Analisis per Kategori — Pure CAG vs Pure RAG vs Hybrid RAG-CAG

Sumber: `benchmark_raw_traces.jsonl` eksperimen ini dan `docs/exp-039_e2e_fresh_precedence/benchmark_raw_traces.jsonl`.
Hybrid memakai jawaban tool deterministik untuk kurikulum (0 token) dan generator untuk regulasi/SOP.

| Kategori | Arsitektur | n | Fact Recall | Semantic Sim | P50 (ms) | Tokens/turn |
|---|---|---:|---:|---:|---:|---:|
| Silabus Wajib | Pure CAG | 297 | 79.57% | 0.6747 | 4092.4 | 346.4 |
| Silabus Wajib | Pure RAG | 297 | 94.85% | 0.8736 | 3320.2 | 263.1 |
| Silabus Wajib | Hybrid RAG-CAG | 297 | 62.26% | 0.6091 | 195.6 | 0.0 |
| Silabus Pilihan | Pure CAG | 72 | 80.02% | 0.6794 | 4084.6 | 330.5 |
| Silabus Pilihan | Pure RAG | 72 | 94.71% | 0.8876 | 3291.6 | 233.0 |
| Silabus Pilihan | Hybrid RAG-CAG | 72 | 64.76% | 0.6127 | 203.2 | 4.1 |
| Regulasi Akademik | Pure CAG | 62 | 29.67% | 0.6993 | 4200.9 | 326.4 |
| Regulasi Akademik | Pure RAG | 62 | 22.63% | 0.6605 | 3786.1 | 260.7 |
| Regulasi Akademik | Hybrid RAG-CAG | 62 | 38.62% | 0.7226 | 3776.9 | 205.0 |
| SOP Layanan | Pure CAG | 18 | 32.99% | 0.7612 | 4190.9 | 317.6 |
| SOP Layanan | Pure RAG | 18 | 13.67% | 0.6559 | 3498.7 | 232.9 |
| SOP Layanan | Hybrid RAG-CAG | 18 | 38.42% | 0.7544 | 3993.7 | 220.5 |

## Temuan

1. **Silabus (369 butir):** Pure RAG unggul tajam (fact recall ~94,9% vs CAG ~79,7% vs Hybrid ~62,5%). Retrieval top-3 memberi konteks silabus eksplisit; CAG hanya mengandalkan pengetahuan hafalan di system prompt.
2. **Regulasi & SOP (80 butir):** Hybrid unggul (regulasi ~38,6%, SOP ~38,4%) karena rute CAG + generator menyintesis aturan; RAG murni paling lemah (regulasi ~22,6%, SOP ~13,7%) karena chunk silabus tidak memuat aturan akademik.
3. **Biaya:** Hybrid menyelesaikan mayoritas kueri silabus lewat tool deterministik: P50 ~0,20 s dan ~0 token pada kategori silabus, versus ~3,3–4,1 s dan ~230–346 token untuk CAG/RAG.

## Batasan Metrik

Fact recall menghitung kemunculan kode MK, SKS, dan kata kunci pada jawaban. Jawaban tool Hybrid sengaja berupa daftar ringkas, sehingga metrik ini menghukum keringkasan yang oleh desain diinginkan pengguna. Klaim "RAG menjawab lebih baik" karena itu hanya berlaku untuk kelengkapan konten, bukan untuk adekuasi jawaban secara umum; uji adekuasi manusia belum dijalankan.
