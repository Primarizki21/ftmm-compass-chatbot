# Ringkasan Benchmark: Ablasi Single-Embed

- Model embedding: `nomic-embed-text-v2-moe`
- Jumlah kueri: 449
- Konsumen vektor: 3 (Tier 2, fallback, retriever)
- Vektor 1 panggilan vs 3 panggilan: identik

| Metrik (ms) | Mean | P50 | P95 |
|---|---|---|---|
| 1 panggilan (shared) | 188.8 / 183.8 / 212.0 |
| 3 panggilan (separate) | 558.6 / 554.5 / 588.1 |
| Overhead | 369.8 / 369.5 / 411.7 |

## Kesimpulan

Berbagi satu vektor menghilangkan 2 panggilan embedding per giliran. Karena vektor yang dihasilkan identik, ablasi ini mengukur biaya latensi murni dari pemisahan konsumen, bukan perbedaan kualitas routing atau retrieval.
