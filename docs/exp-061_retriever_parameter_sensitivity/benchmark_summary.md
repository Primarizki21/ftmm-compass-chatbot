# Exp-061 - Sensitivitas Parameter Retriever

## Hipotesis

Parameter standar literatur (`k_rrf=60`, bobot dense/sparse 1.0) tetap kompetitif pada dataset IR 149 kueri, dan cutoff skor chunk regulasi 0.45 dapat dipertahankan atau diganti berdasarkan bukti retrieval 80 kueri regulasi.

## Setup

- Course IR: 149 kueri `ir_eval_dataset.json` (target course ids), embedding lokal `nomic-embed-text-v2-moe`; dense FAISS top-30, BM25 top-30, RRF top-5; sensitivitas `k_rrf` [10, 20, 40, 60, 80, 100, 200] dan rasio bobot [(1.0, 1.0), (1.5, 1.0), (1.0, 1.5), (0.5, 1.0), (1.0, 0.5)].
- Regulasi: 80 kueri dari trace CAG regulasi dengan `expected_chunk_ids`; retrieve top-10, cutoff grid 0.25–0.65 step 0.01, top-k 1–5; setiap chunk dicek keanggotaan di expected set.

## Hasil Course Retrieval

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Dense only | 0.7651 | 0.8456 | 0.8725 | 0.8158 |
| BM25 only | 0.5705 | 0.7047 | 0.7517 | 0.6506 |
| RRF k=60 w=1/1 (produksi) | 0.6980 | 0.7718 | 0.8322 | 0.7450 |

`k_rrf` terbaik menurut Hit@3: 10 (0.7919). CV 5-fold: k terpilih per fold [10, 10, 10, 10, 10], validation Hit@3 terpilih 79.1% vs produksi 77.08%.

## Hasil Regulasi

Cutoff terpilih: **0.38** (produksi 0.45). Tanpa cutoff top-3 hit@3 83.75%, retained 3.0 chunk/kueri, relevant retained 1.01.
Pada cutoff terpilih: 83.75% hit@3, 2.98 chunk/kueri.
CV 5-fold: cutoff terpilih per fold [0.39, 0.38, 0.38, 0.38, 0.38], validation hit@3 terpilih 82.5% vs produksi 0.45 73.75%.
Top-k produksi (3) pada cutoff 0.45: hit@3 73.75%.

## Batas

Label relevansi chunk regulasi adalah `expected_chunk_ids` dari trace sebelumnya (bukan penilaian manusia); parameter course dievaluasi pada 149 kueri IR yang sama dengan eksperimen awal; reformulasi LLM tidak diuji.
