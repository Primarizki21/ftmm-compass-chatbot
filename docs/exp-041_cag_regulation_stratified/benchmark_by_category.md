# Analisis per Kategori: CAG vs RAG Regulasi

| Kategori | n | CAG Fact | RAG Fact | Delta | CAG Semantic | RAG Semantic | CAG P50 | RAG P50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Regulasi Akademik | 62 | 50.08% | 44.64% | +5.44 pp | 0.7962 | 0.7932 | 4457.4 ms | 3554.9 ms |
| SOP Layanan | 18 | 46.03% | 43.21% | +2.82 pp | 0.8050 | 0.8011 | 4665.4 ms | 5053.2 ms |

## Paired Bootstrap (10.000 resample)

- Fact recall delta: **+4.85 pp** (95% CI +2.31 .. +7.57); CAG menang 50, RAG menang 23, tie 7.
- Semantic delta: **+0.0032** (95% CI -0.0071 .. +0.0138); CAG menang 42, RAG menang 38, tie 0.

## Routing / FRR Failures

- Total failure: 10/80.
- `380` (Regulasi Akademik): route_mismatch; route=`SKS_CALCULATION`; Bu, berapa maksimal SKS MBKM yang bisa dikonversi?
- `386` (Regulasi Akademik): tier2_false_refusal; route=`REGULATION_SOP`; Bu, apakah boleh makan atau minum saat kuliah luring?
- `387` (Regulasi Akademik): tier2_false_refusal; route=`REGULATION_SOP`; Pak, kalau saya sakit saat ujian apakah bisa dapat ujian susulan?
- `389` (Regulasi Akademik): route_mismatch; route=`SKS_CALCULATION`; Pak, kalau IPS saya semester ini cuma 2.15 tapi saya sedang merencanakan ikut MBKM semester depan, apakah jatah SKS saya
- `399` (Regulasi Akademik): route_mismatch; route=`SKS_CALCULATION`; Pak, kalau saya ingin mempercepat kelulusan dalam 7 semester, berapa SKS yang harus saya capai tiap milestone?
- `408` (Regulasi Akademik): route_mismatch; route=`SKS_CALCULATION`; Bu, apakah boleh mengambil SKS maksimal (24 SKS) jika saya juga ingin mengikuti Capstone Project yang bobotnya besar?
- `412` (SOP Layanan): tier2_false_refusal; route=`REGULATION_SOP`; Bu, kalau saya mau legalisir KHS atau ambil transkrip nilai, prosedurnya bagaimana?
- `421` (SOP Layanan): route_mismatch; route=`SKS_CALCULATION`; Pak, IPS saya turun dan saya hanya boleh ambil 18 SKS, tetapi saya juga harus mengambil KRS MBKM. Bagaimana cara memasti
- `429` (Regulasi Akademik): tier2_false_refusal; route=`REGULATION_SOP`; Bu, instansi PKL saya tiba-tiba membatalkan. Apa yang harus saya lakukan agar tetap bisa PKL semester ini?
- `431` (Regulasi Akademik): tier2_false_refusal; route=`REGULATION_SOP`; Bu, jika saya ingin pindah tempat PKL di tengah jalan, apakah laporan dan logbook harus diulang dari awal?

## Cache Zero-Hit

- Query CAG tanpa cache hit: 5/80.
- Query pertama adalah cold start; zero-hit berikutnya menunjukkan eviction/TTL atau jeda retry.
