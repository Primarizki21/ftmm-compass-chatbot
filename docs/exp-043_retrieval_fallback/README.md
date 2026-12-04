# Exp-043: Kalibrasi Retrieval Fallback Routing Regulasi/SOP

## Tujuan
Mengukur akurasi rute dan gate ketika Jev gagal total dan sistem memakai retrieval fallback.

## Metodologi
- 80 QA dari GT_MASTER: 62 Regulasi Akademik + 18 SOP Layanan.
- Satu embedding bersama per kueri; Tier 2 dan System-1 Decider memakai vektor yang sama.
- Tidak ada generasi jawaban; pengukuran hanya routing, gate, dan latensi.
- Target rute seluruh stratum: REGULATION_SOP.
- Jev client sengaja dibuat melempar timeout; seluruh keputusan berasal dari retrieval fallback.

## Artefak
- `benchmark_summary.md`
- `benchmark_metrics.csv`
- `benchmark_results.json`
- `benchmark_raw_traces.jsonl`

## Reproduksi
```bash
uv run --env-file .env python scripts/evaluate_routing_gate_remediation.py --force-fallback --output-dir docs/exp-043_retrieval_fallback
```
