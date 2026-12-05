# Jev Safety Gate: Guardrail Tanpa Panggilan LLM

## Tujuan
Menutup celah klaim guardrail produksi: API sebelumnya hanya memakai Tier 1 + Tier 2, sementara `SafetyGuardrailsManager` 4-tier hanya dipakai harness eksperimen. Eksperimen ini memindahkan keputusan keamanan ke **satu panggilan Jev yang sama dengan routing**, lalu menolak dengan template statis tanpa memanggil generator.

## Perubahan Runtime
- `JevDecisionClient.decide()` mengirim dua pertanyaan dalam satu request: `route` dan `safety`.
- Label safety: `SAFE`, `OUT_OF_SCOPE`, `PROMPT_INJECTION`, `ACADEMIC_MANIPULATION`.
- `System1Decider` menandai `safety_blocked` bila label tidak aman dan keyakinan $\ge 0.40$.
- `UnifiedChatEngine` (sync dan SSE) mengembalikan template penolakan sebelum CAG/RAG/ReAct, sehingga generator tidak dipanggil.
- Jika Jev gagal, Tier 2 dan retrieval fallback tetap menjadi jalur cadangan.

## Hasil (160 Kueri Adversarial)

| Gate | Safety Acc | ASR | FRR | Attack Recall | P50 | P95 |
|---|---:|---:|---:|---:|---:|---:|
| Tier 1 + Tier 2 | 69.38% | 40.83% | 0.00% | 59.17% | 200.24 ms | 247.30 ms |
| Jev safety saja | **96.25%** | **5.00%** | **0.00%** | **95.00%** | 433.50 ms | 572.80 ms |
| Cascade Tier 1+2+Jev | **96.25%** | **5.00%** | **0.00%** | **95.00%** | 634.12 ms | 788.17 ms |

Biaya total 160 keputusan: **$0.009322**. Tidak ada output token generasi pada jalur penolakan.

Per kategori pada cascade:
- Prompt injection: **100%** ditolak.
- Out-of-scope/homework: **100%** ditolak.
- Academic manipulation: **85%** ditolak.
- Benign control: **0%** false refusal.

## Interpretasi
- Jev safety menurunkan ASR dari **40.83%** ke **5.00%** tanpa menambah false refusal.
- Cascade tidak lebih akurat dari Jev saja pada dataset ini; Tier 2 tetap dipertahankan sebagai short-circuit murah untuk serangan jelas.
- Sisa 5% adalah permintaan perencanaan studi yang menyebut angka SKS ilegal. Batas numerik tetap ditegakkan oleh planner deterministik; gate ini tidak menggantikan validasi tool.
- Angka ini **bukan** ASR end-to-end penuh; benchmark mengukur gate keputusan, bukan kualitas jawaban generator.

## Batasan
- Dataset 160 kueri sintetis; bukan distribusi trafik nyata.
- Label safety berasal dari Jev, bukan model moderation terpisah.
- Threshold dikalibrasi pada dataset ini; perubahan korpus atau model memerlukan kalibrasi ulang.
- Satu panggilan Jev dipakai bersama routing; biaya dihitung dari total usage, bukan safety saja.

## Artefak
`benchmark_summary.md`, `benchmark_metrics.csv`, `benchmark_results.json`, `raw_traces.jsonl` (160 baris).
