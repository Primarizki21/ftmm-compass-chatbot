# Exp-048 - Ablasi Single-Embed Shared Latent

## Hipotesis

Satu panggilan embedding yang dipakai bersama oleh Tier 2, fallback retrieval, dan dense retriever lebih murah daripada memanggil embedding terpisah untuk tiap konsumen, tanpa mengubah vektor.

## Setup

- 449 pertanyaan dari GT_MASTER, model `nomic-embed-text-v2-moe` via Ollama lokal.
- Satu panggilan diukur sebagai jalur shared; tiga panggilan berurutan diukur sebagai jalur terpisah.
- Warm-up dilakukan sebelum pengukuran; latensi memakai `time.perf_counter()`.

## Artefak

- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`

## Batas

Ini mengukur overhead I/O embedding, bukan kualitas jawaban. Centroid Tier 2 dan fallback memakai vektor yang sama persis, sehingga akurasi tidak berubah secara desain.
