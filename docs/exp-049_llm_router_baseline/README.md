# Exp-049 - Baseline Router LLM

## Hipotesis

Router berbasis LLM generatif (model yang sama dengan renderer) menghasilkan akurasi tinggi tetapi membayar satu panggilan autoregresif per giliran sebelum jawaban dibuat.

## Setup

- Model: `deepseek-v4.1-flash`, temperature 0, maksimum 64 token output.
- Probe 6 kelas: 92 item dari artefak benchmark router (12 per kelas, 32 regulasi/SOP).
- Himpunan routing: 449 item GT_MASTER, label harapan dari `source_type`.
- Checkpoint per item di `_checkpoint.jsonl`; resume melewati item yang sudah selesai.

## Artefak

- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`

## Batas

Baseline ini mengukur kualitas label dan biaya latensi/token, bukan kualitas jawaban akhir. Harga per token tidak dihitung karena tabel harga provider tidak ada di repo.
