# Exp-041: Stratified CAG vs RAG pada Regulasi FTMM

## Tujuan

Mengukur apakah CAG penuh (262 chunk regulasi di system prompt) mengungguli RAG top-3 pada korpus yang sama, serta apakah prompt caching benar-benar terjadi pada generator hosted OpenCode.

## Konfigurasi

- Dataset: `data/ground_truth/gt_master.json` (80 QA: 62 Regulasi Akademik + 18 SOP Layanan)
- Korpus: 262 chunk regulasi; hash `4c35d6664fca1cbd`
- Generator: `deepseek-v4.1-flash` (snapshot 1017); embedding: `nomic-embed-text-v2-moe`
- Sesi CAG/RAG: `cag-reg-20261204-cag` / `cag-reg-20261204-rag`
- CAG: 0 ms retrieval; RAG: FAISS top-3 dari korpus yang sama
- Instruksi sistem identik; perbedaan hanya pada context yang dikirim

## Hasil Ringkas

| Arsitektur | Fact Recall | Semantic Sim | P50 | Prompt Tokens | Cache Hit | Biaya Est. |
|---|---:|---:|---:|---:|---:|---:|
| **Pure CAG** | **49.17%** | **0.7982** | 4532.7 ms | 27.184,7 | **93.58%** | $0.0406 |
| **Pure RAG** | 44.32% | 0.7950 | **4127.3 ms** | 610,2 | 6.29% | **$0.0184** |

Paired fact recall delta: **+4.85 pp** (95% CI +2.31 .. +7.57); CAG menang 50/80.
Paired semantic delta: **+0.0032** (95% CI -0.0071 .. +0.0138).

## Temuan Utama

1. CAG penuh memberi keunggulan fact recall kecil (+4.85 pp) pada korpus identik.
2. Cache bekerja: 93.58% prompt token CAG terkena cache; warm cache 94.77%.
3. CAG tetap 2.2x lebih mahal dan +405 ms lebih lambat pada P50 karena prompt 27k token.
4. RAG Hit@3 86.25%; masih ada 13.75% QA yang chunk relevannya tidak masuk top-3.
5. Routing stratum ini lemah: FRR 6.25% dan routing accuracy 93.75%; 5 false refusal + 5 misroute SKS.

## Keputusan

CAG penuh tidak dijadikan default produksi. CAG produksi tetap prompt statis ~1.5k token. Full 449 QA ditunda sampai FRR dan misroute diperbaiki. Framing hasil: trade-off kualitas vs biaya/latensi, bukan klaim CAG mengalahkan RAG.

## Artefak

- `benchmark_summary.md`
- `benchmark_metrics.csv`
- `benchmark_results.json`
- `benchmark_raw_traces.jsonl`
- `benchmark_by_category.csv`
- `benchmark_by_category.md`
- `benchmark_paired_stats.json`
- `scripts/evaluate_cag_regulation_stratified.py`
- `scripts/analyze_cag_regulation_stratified.py`
- `tests/test_cag_regulation_stratified.py`
