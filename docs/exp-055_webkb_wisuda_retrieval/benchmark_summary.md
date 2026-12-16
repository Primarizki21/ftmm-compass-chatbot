# exp-055 — Mini-eval Retrieval Web KB + Wisuda (Hit@k)

Embedding: `nomic-embed-text-v2-moe` lokal, retrieval-only (tanpa generator/Jev). Indeks baru 797 chunk vs baseline 262 chunk.

| Arm | Dataset | n | Hit@3 | Hit@5 |
|---|---|---|---|---|
| new | web_gold | 70 | 78.57% | 81.43% |
| new | wisuda | 10 | 90.00% | 90.00% |
| new | gt_regulasi | 62 | 82.26% | 82.26% |
| baseline | web_gold | 70 | 0.00% | 0.00% |
| baseline | wisuda | 10 | 10.00% | 10.00% |
| baseline | gt_regulasi | 62 | 80.65% | 80.65% |

Batas: `gt_regulasi` Hit@3 memakai overlap kata jawaban ≥0.35 sebagai proksi kata kunci, bukan penilaian manusia. GT wisuda adalah berkas lokal `data/ground_truth/gt_wisuda.json`, belum tersinkron ke Google Sheet GT_MASTER.
