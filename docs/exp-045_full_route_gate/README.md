# Exp-045: Full GT_MASTER Routing Gate

## Tujuan

Memvalidasi routing dan Tier 2 gate pada seluruh 449 QA GT_MASTER setelah perbaikan fallback retrieval dan anchor gate elektro.

## Metodologi

- Seluruh 449 QA: 369 silabus (297 wajib + 72 pilihan) dan 80 regulasi/SOP (62 regulasi + 18 SOP).
- Expected route: silabus -> `COURSE_DISCOVERY`; regulasi/SOP -> `REGULATION_SOP`.
- Tolerant match silabus: `COURSE_DISCOVERY`, `PREREQUISITE`, `DEGREE_PLANNING`.
- Satu embedding per kueri; vektor yang sama dipakai Tier 2 dan Jev decider.
- Tidak ada retrieval, generasi jawaban, atau pemanggilan tool.
- Trace ditulis per kueri agar run dapat dilanjutkan tanpa mengulang request Jev.

## Acceptance

- Strict route accuracy >= 447/449.
- Nol regulasi/SOP yang dirutekan ke `SKS_CALCULATION`.
- False refusal rate <= 1.34% (maksimal 6/449).

## Artefak

- `benchmark_summary.md`
- `benchmark_metrics.csv`
- `benchmark_results.json`
- `benchmark_raw_traces.jsonl`

## Reproduksi

```bash
uv run --env-file .env python scripts/evaluate_full_route_gate.py
```
