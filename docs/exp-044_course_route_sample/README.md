# Exp-044: Course Route Sample

## Tujuan
Memverifikasi bahwa perbaikan gate regulasi/SOP tidak menggeser rute kueri silabus ke `SKS_CALCULATION`, `REGULATION_SOP`, atau false refusal.

## Metodologi
- Sampel 100 QA: 20 per prodi; 5 QA silabus pilihan per prodi yang memiliki katalog pilihan, sisanya silabus wajib. Teknik Industri tidak memiliki MK pilihan di katalog sehingga seluruh 20 kuerinya berasal dari silabus wajib.
- Seed tetap `20261204`; sampler deterministik, ID sampel disimpan di `sample_ids.json`.
- Setiap `source_id` dipetakan ke katalog melalui prodi eksplisit di pertanyaan atau kode unik.
- Satu embedding bersama per kueri; Tier 2 dan System-1 Decider memakai vektor yang sama.
- Tidak ada generasi jawaban; pengukuran hanya routing, gate, dan latensi.
- Tolerant match mengikuti baseline exp-039: `COURSE_DISCOVERY`, `PREREQUISITE`, `DEGREE_PLANNING`; strict match hanya `COURSE_DISCOVERY`.

## Artefak
- `sample_ids.json`
- `benchmark_summary.md`
- `benchmark_metrics.csv`
- `benchmark_results.json`
- `benchmark_raw_traces.jsonl`

## Reproduksi
```bash
uv run --env-file .env python scripts/evaluate_course_route_sample.py
```
