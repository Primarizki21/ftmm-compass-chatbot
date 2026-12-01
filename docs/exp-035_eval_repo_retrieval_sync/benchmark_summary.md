# Sinkronisasi Hasil Retrieval Repo Eval

## Provenance

- Repo sumber: `/home/primarizki/project/FTMM_Compass_chatbot_eval`
- HEAD repo eval: `7216006af6e39dcea15d9fefd39d3a20f2886bb9`
- Branch: `main`; ahead of `origin/main`: 15 commit.
- Manifest run: `bm25-uid`, `dense-uid`, `hybrid-reformulasi-uid`, `hybrid-rrf-uid`
- Cakupan: agregat metrik retrieval; tanpa teks soal, jawaban, atau trace mentah.
- Catatan: manifest mencatat `n_unit=269`; tabel memakai unit yang dikelompokkan (149 ir_eval + 90 complexity).

## Ringkasan Retrieval (semua unit)

| Metode | Dataset | n | Hit@1 | Hit@5 | MRR@5 | NDCG@5 | P50 (ms) | P95 (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| BM25 (Sparse) | complexity | 90 | 0.5444 | 0.8222 | 0.6576 | 0.6625 | 1.28 | 2.03 |
| BM25 (Sparse) | ir_eval | 149 | 0.5034 | 0.7047 | 0.5865 | 0.5471 | 1.73 | 4.52 |
| Dense (Embedding) | complexity | 90 | 0.7889 | 0.9222 | 0.8491 | 0.8490 | 319.81 | 458.86 |
| Dense (Embedding) | ir_eval | 149 | 0.7114 | 0.8389 | 0.7642 | 0.7216 | 287.49 | 410.91 |
| Hybrid RRF (Sparse + Dense) | complexity | 90 | 0.7556 | 0.9111 | 0.8161 | 0.8093 | 277.84 | 317.90 |
| Hybrid RRF (Sparse + Dense) | ir_eval | 149 | 0.6510 | 0.8054 | 0.7142 | 0.6822 | 298.78 | 389.83 |
| Hybrid + Query Reformulation | complexity | 90 | 0.7889 | 0.9444 | 0.8500 | 0.8446 | 1737.12 | 2425.60 |
| Hybrid + Query Reformulation | ir_eval | 149 | 0.7315 | 0.8993 | 0.7993 | 0.7618 | 1701.58 | 2457.13 |

## Kelompok Terlemah: SEMANTIC_PARAPHRASE

| Metode | Dataset | n | Hit@1 | Hit@5 | MRR@5 |
|---|---|---:|---:|---:|---:|
| BM25 (Sparse) | complexity | 30 | 0.2667 | 0.6333 | 0.4050 |
| Dense (Embedding) | complexity | 30 | 0.5000 | 0.7667 | 0.6194 |
| Hybrid RRF (Sparse + Dense) | complexity | 30 | 0.5000 | 0.7333 | 0.5761 |
| Hybrid + Query Reformulation | complexity | 30 | 0.6333 | 0.8333 | 0.7000 |

## Run Ground Truth Historis

| Run | Model | n | Hit@1 | Hit@5 | MRR@5 | BERT F1 | ROUGE-L | TTFT P50 (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lokal-llama3.2-3b-dense-embedding-k3 | llama3.2:3b | 449 | 0.9512 | 0.9973 | 0.9738 | 0.7776 | 0.3986 | 8918.2 |

## Temuan

1. Dense mengungguli BM25 pada kedua dataset; Hybrid RRF berada di antara keduanya, bukan penjumlahan kualitas.
2. Query reformulation menaikkan Hit@5 ir_eval dari 0.8054 ke 0.8993, dengan biaya latensi P50 ~1.7 s.
3. `SEMANTIC_PARAPHRASE` adalah kelompok terlemah untuk semua metode; ini target perbaikan berikutnya.
4. Run ground truth `llama3.2:3b` bersifat historis; kualitas generasi bukan objek klaim riset.

## Artefak

- `benchmark_metrics.csv`: agregat per run, dataset, dan kelompok.
- `benchmark_results.json`: provenance, manifest, dan agregat terstruktur.
- `benchmark_summary.md`: ringkasan ini.
- Skrip: `scripts/sync_eval_repo_ledger.py`.
