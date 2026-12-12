# Second-Embedding Semantic Similarity (Cross-Check)

- Primary model: `nomic-embed-text-v2-moe`; second model: `qwen3-embedding:0.6b` (Ollama lokal).
- Items: 449 (pasangan referensi vs jawaban Hybrid dari trace Exp-046).

| Model | Mean semantic similarity |
|---|---|
| nomic-embed-text-v2-moe (recomputed) | 0.6349 |
| nomic-embed-text-v2-moe (stored, Exp-046) | 0.6349 |
| qwen3-embedding:0.6b | 0.6792 |

- Delta (second - primary): +0.0443
- Pearson r antar-similarity per item: 0.9333

| Source type | n | Primary | Second |
|---|---|---|---|
| Regulasi Akademik | 62 | 0.7350 | 0.7939 |
| SOP Layanan | 18 | 0.7853 | 0.8386 |
| Silabus Pilihan | 72 | 0.6174 | 0.6454 |
| Silabus Wajib | 297 | 0.6091 | 0.6537 |

Interpretation: see EXPERIMENT_LEDGER Exp-052.
