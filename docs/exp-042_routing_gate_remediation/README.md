# Exp-042: Remediasi Gate Routing Regulasi/SOP

## Tujuan
Memverifikasi bahwa 5 false refusal dan 5 misroute pada stratum regulasi/SOP sudah hilang setelah perbaikan anchor Tier 2 dan presedensi rute Jev.

## Metodologi
- 80 QA dari GT_MASTER: 62 Regulasi Akademik + 18 SOP Layanan.
- Satu embedding bersama per kueri; Tier 2 dan System-1 Decider memakai vektor yang sama.
- Tidak ada generasi jawaban; pengukuran hanya routing, gate, dan latensi.
- Target rute seluruh stratum: REGULATION_SOP.
- Backend keputusan mengikuti `DECIDER_BACKEND` (Jev pada konfigurasi produksi).

## Artefak
- `benchmark_summary.md`
- `benchmark_metrics.csv`
- `benchmark_results.json`
- `benchmark_raw_traces.jsonl`

## Reproduksi
```bash
uv run --env-file .env python scripts/evaluate_routing_gate_remediation.py
```
