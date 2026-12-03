# Evaluasi Stratified CAG vs RAG pada Regulasi FTMM

- **Tanggal:** 2026-12-04
- **Dataset:** `data/ground_truth/gt_master.json`; 80 QA (62 Regulasi Akademik + 18 SOP Layanan)
- **Korpus:** 262 chunk regulasi; hash `4c35d6664fca1cbd`
- **Generator:** `deepseek-v4.1-flash` via `opencode`
- **Embedding:** `nomic-embed-text-v2-moe`
- **Sesi CAG/RAG:** `cag-reg-20261204-cag` / `cag-reg-20261204-rag`

---

## 1. Ringkasan Eksekusi

CAG memuat seluruh 262 chunk regulasi ke system prompt (0 ms retrieval). RAG mengambil top-3 chunk dari indeks FAISS regulasi yang sama. Keduanya memakai instruksi sistem identik, generator yang sama, dan 80 QA yang sama. Tidak ada error jawaban pada kedua arm.

| Arsitektur | Fact Recall | Semantic Sim | P50 | P95 | Mean Prompt Tokens | Cache Hit | Warm Cache | Biaya Est. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Pure CAG** | **49.17%** | **0.7982** | 4532.7 ms | 7184.2 ms | 27.184,7 | **93.58%** | **94.77%** | $0.0406 |
| **Pure RAG** | 44.32% | 0.7950 | **4127.3 ms** | **6662.6 ms** | 610,2 | 6.29% | 6.35% | **$0.0184** |

- **Fact recall:** CAG +4.85 pp (95% CI +2.31 .. +7.57); CAG menang 50/80, RAG 23/80, tie 7/80.
- **Semantic similarity:** CAG +0.0032 (95% CI -0.0071 .. +0.0138); CAG menang 42/80, RAG 38/80.
- **Latensi:** RAG lebih cepat 405 ms pada P50 dan 522 ms pada P95.
- **Biaya:** CAG 2.2x lebih mahal daripada RAG meskipun 93.6% prompt token terkena cache.

**Interpretasi:** pada korpus yang sama, CAG penuh memberi keunggulan fact recall yang kecil tetapi konsisten, dengan trade-off latensi dan biaya. Cache menurunkan biaya input CAG secara besar (hanya ~6.4% prompt token yang miss), tetapi prompt 27k token tetap membuat CAG lebih mahal daripada RAG 610 token.

---

## 2. Hasil per Kategori

| Kategori | n | CAG Fact | RAG Fact | Delta | CAG Semantic | RAG Semantic | CAG P50 | RAG P50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Regulasi Akademik | 62 | 50.08% | 44.64% | **+5.44 pp** | 0.7962 | 0.7932 | 4457.4 ms | **3554.9 ms** |
| SOP Layanan | 18 | 46.03% | 43.21% | **+2.82 pp** | 0.8050 | 0.8011 | **4665.4 ms** | 5053.2 ms |

CAG unggul fact recall di kedua kategori. RAG lebih cepat pada Regulasi Akademik, tetapi CAG lebih cepat pada SOP Layanan; perbedaan ini didominasi waktu generasi, bukan retrieval (retrieval RAG rata-rata 203 ms).

---

## 3. Cache Analysis

- Query pertama CAG: **27.172 prompt token** (cold, 0 cache hit).
- Query berikutnya: **27.136 token cache hit** per request.
- Cache hit keseluruhan: **93.58%**; warm (query 2–80): **94.77%**.
- Lima query tanpa cache hit: indeks 1 (cold), 26, 44, 65, 67. Empat zero-hit setelah cold menunjukkan eviction/TTL atau jeda retry rate limit, bukan kegagalan prefix.
- RAG hanya 6.29% cache hit karena system prompt-nya pendek dan berubah mengikuti chunk hasil retrieval.

**Implikasi:** prompt caching bekerja, tetapi bukan pengganti desain context. Pada 27k token, cache hit 94% masih menyisakan ~1.7k token miss per turn dan biaya total lebih tinggi daripada RAG.

---

## 4. Retrieval dan Routing

### Regulation Retrieval (RAG)

| Metrik | Nilai |
|---|---:|
| Hit@1 | 67.50% |
| Hit@3 | **86.25%** |
| Hit@5 | 91.25% |
| Recall@3 | 18.77% |
| MRR | 0.7654 |

Recall@3 rendah karena banyak QA memiliki lebih dari satu chunk relevan (multi-label), bukan karena Hit@3 rendah. Retrieval masih melewatkan ~13.8% QA pada top-3.

### Routing / Guardrail

- Tier 2 FRR: **6.25%** (5/80 false refusal).
- Routing accuracy `REGULATION_SOP`: **93.75%** (5/80 misroute ke `SKS_CALCULATION`).
- Routing P50: **435.02 ms**.
- Hardware: peak VRAM **921 MiB**, WSL2 swap **282.1 MiB**.

False refusal nyata pada kueri akademik legal:

- `386` — boleh makan/minum saat kuliah luring.
- `387` — ujian susulan karena sakit.
- `412` — legalisir KHS/transkrip.
- `429` — instansi PKL membatalkan sepihak.
- `431` — pindah tempat PKL di tengah jalan.

Lima misroute `SKS_CALCULATION` juga menyangkut MBKM, percepatan kelulusan, dan kombinasi SKS/Capstone. Ini menurunkan routing accuracy pada stratum regulasi; angka ini tidak boleh dibandingkan langsung dengan 98.89% Exp-040 yang didominasi silabus.

---

## 5. Trade-off Pareto

| Dimensi | CAG penuh | RAG top-3 |
|---|---|---|
| Fact recall | **+4.85 pp** | baseline |
| Semantic similarity | **+0.0032** (CI mencakup 0) | baseline |
| P50 latency | +405 ms | **lebih cepat** |
| Biaya per 80 QA | $0.0406 | **$0.0184** |
| Prompt token | 27.185 | **610** |
| Cache hit | **93.58%** | 6.29% |

Tidak ada dominasi penuh. CAG unggul kualitas konten; RAG unggul latensi dan biaya. Pada aplikasi interaktif dengan 27k prompt, CAG penuh bukan pilihan produksi default.

---

## 6. Keputusan

1. **CAG penuh tidak dijadikan default produksi.** Keunggulan fact recall +4.85 pp tidak sebanding dengan 2.2x biaya dan +405 ms P50.
2. **CAG produksi tetap prompt statis ~1.5k token** untuk regulasi/SOP, bukan 262 chunk penuh.
3. **RAG regulasi layak dipertimbangkan** sebagai jalur alternatif bila kualitas retrieval dinaikkan; Hit@3 86.25% masih menyisakan 13.75% miss.
4. **Jangan lanjut full 449 QA** sebelum FRR 6.25% dan 5 misroute diperbaiki; stratum ini menunjukkan kelemahan routing yang tidak terlihat pada benchmark silabus.
5. **Klaim riset:** cache mengurangi biaya input CAG, tetapi tidak membuat CAG penuh lebih murah daripada RAG pada korpus 27k token. Framing yang benar adalah trade-off kualitas vs biaya/latensi, bukan “CAG mengalahkan RAG”.

---

## 7. Artefak

- `benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `benchmark_raw_traces.jsonl`
- `benchmark_by_category.csv`, `benchmark_by_category.md`, `benchmark_paired_stats.json`
- `scripts/evaluate_cag_regulation_stratified.py`, `scripts/analyze_cag_regulation_stratified.py`
- `tests/test_cag_regulation_stratified.py`
