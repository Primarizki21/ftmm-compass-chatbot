# Exp-035: Sinkronisasi Hasil Retrieval Repo Eval

Eksperimen ini menyalin agregat retrieval dari repo eval ke buku induk repo ini. Tidak ada teks soal, jawaban, atau trace mentah yang disalin.

- Repo sumber: `/home/primarizki/project/FTMM_Compass_chatbot_eval`
- HEAD: `7216006af6e39dcea15d9fefd39d3a20f2886bb9`
- Branch: `main`; ahead of `origin/main`: 15 commit.
- Run: `bm25-uid`, `dense-uid`, `hybrid-reformulasi-uid`, `hybrid-rrf-uid`
- Cakupan: BM25, Dense, Hybrid RRF, Hybrid + Query Reformulation; dataset ir_eval dan complexity; top_k=5.

Lihat `benchmark_summary.md` untuk tabel dan temuan.
