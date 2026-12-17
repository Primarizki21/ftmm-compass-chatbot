# Exp-058 - Kalibrasi Ambang Tier 2 Hybrid Gate

- Skrip: `scripts/evaluate_tier2_gate_calibration.py`
- Test: `tests/test_tier2_gate_calibration.py`
- Dataset: GT_MASTER, intent disambiguation, adversarial red-team, adversarial eval (lihat `benchmark_summary.md`)
- Artefak: `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`, `anchor_audit.json`

## Cara jalan

```bash
uv run --env-file .env python scripts/evaluate_tier2_gate_calibration.py
```
