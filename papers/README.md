# FTMM COMPASS — Master Literature & Research Papers Repository

Repositori literatur ilmiah, acuan teoritis, dan studi komparatif peer-reviewed untuk pengembangan arsitektur **FTMM COMPASS Academic Chatbot**. Direktori ini mengompilasi paper bereputasi dari **OpenAlex**, **ACM Digital Library**, **IEEE Xplore**, **ACL Anthology**, **NeurIPS/ICLR**, dan **arXiv** yang menjadi landasan ilmiah dalam perancangan sistem dan penulisan Laporan Tugas Akhir / Paper Ilmiah (BAB 2 Tinjauan Pustaka, BAB 3 Metodologi, & BAB 4 Pembahasan).

> **Index PDF + Markdown & workflow:** [`LITERATURE_INDEX.md`](LITERATURE_INDEX.md)
> PDF baru: `uv run python papers/extract_paper_to_md.py papers/<file>.pdf`, lalu `uv run python papers/build_literature_index.py`.
>
> **Integritas entri:** setiap entri wajib punya DOI atau arXiv ID yang lolos cek OpenAlex/Crossref/arXiv. Entri yang tidak dapat diverifikasi dihapus dari registry, bukan dipertahankan; penanda `[UNVERIFIED]` hanya dipakai sementara selama penelusuran sumber. Bacaan harian memakai `data/ground_truth/literatur.csv` lokal.
>
> **Registry vs bibliografi paper:** `data/ground_truth/literatur.json` adalah superset dari `paper/refs.bib` (karya yang dikutip). Entri yang tidak dikutip berstatus bahan bacaan atau riwayat penggantian: `singh2025agenticrag`, `gan2025ragevalsurvey`, dan `sharma2025ragsurvey` digantikan versi peer-reviewed (`liang2025reasoningrag`, `fan2024ragsurvey`, `huang2026ragsurvey`); dua survei terbaru (agentic-era dan stronger-baselines) disimpan sebagai bacaan pendukung tanpa klaim di naskah.

---

## 🏛️ Taksonomi 8 Dimensi Sistemik & Pemetaan Literatur Ilmiah

```
                                  [ FTMM COMPASS CORE SYSTEM ]
                                                │
         ┌──────────────────┬───────────────────┼───────────────────┬──────────────────┐
         ▼                  ▼                   ▼                   ▼                  ▼
   [ PILAR 1 ]        [ PILAR 2 ]         [ PILAR 3 ]         [ PILAR 4 ]        [ PILAR 5 ]
  Hybrid RAG-CAG     System-1 Decider   Cascaded Defense    Neuro-Symbolic     Dense Gazetteer
  Orchestration      & Tool Pruning     4-Tier Guardrails   CSP Degree Planner & Memory State
  (ACM / IEEE)       (NeurIPS / EMNLP)  (ACM CCS / IEEE)    (AIJ / AAAI)       (ACL / EMNLP)
         │                  │                   │                   │                  │
         ├──────────────────┴───────────────────┼───────────────────┴──────────────────┤
         ▼                                      ▼                                      ▼
   [ PILAR 6 ]                            [ PILAR 7 ]                            [ PILAR 8 ]
  Extreme Low-Resource Quantization      Academic Advising Systems              Empirical Evaluation
  (1.58-bit & SLM Edge Scaling)          & Profile Conditioning                 (RAGAS & Ground Truth)
  (ICLR / IEEE TNNLS)                    (IEEE TLT / Computers & Educ)          (EACL / ICLR)
```

---

## 📚 Master Scientific Justification Matrix (8 Pilar Arsitektur)

Tabel berikut menghubungkan secara presisi antara **Modul Implementasi di `src/`**, **Landasan Literatur Peer-Reviewed**, **Formulasi Matematis**, dan **Bukti Empiris di `docs/exp-*/`**:

| No | Pilar / Dimensi | Komponen Modul (`src/`) | Literatur Ilmiah Rujukan & Penulis | Venue / Indeks | DOI / Akses | Bukti Empiris (`docs/exp-*/`) & Berkas Catatan |
|:--:|---|---|---|---|---|:--:|
| 1 | **Pilar 1: Hybrid RAG-CAG** | `src/engine/unified_engine.py`<br>`src/knowledge/retriever.py` | *Don't Do RAG: When Cache-Augmented Generation is All You Need* (Chan et al., 2025) | ACM Web Conference 2025 (WWW '25) | [10.1145/3701716.3715490](https://doi.org/10.1145/3701716.3715490) | `exp-001`, `exp-025`<br>[`02_rag_vs_cag_hybrid.md`](02_rag_vs_cag_hybrid.md) |
| 2 | **Pilar 1: Hybrid RAG-CAG** | `src/engine/unified_engine.py` | *CAIDA: Practical Hybrid Retrieval Agent* (Hamza & Ajam, 2026) | ACM CIKM 2026 | ACM Digital Library | `exp-001`, `exp-019`<br>[`02_rag_vs_cag_hybrid.md`](02_rag_vs_cag_hybrid.md) |
| 3 | **Pilar 1: Hybrid RAG-CAG** | `src/knowledge/retriever.py` | *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (Lewis et al., 2020) | NeurIPS 2020 | UCL Discovery (1.187 sitasi) | `exp-002`, `exp-021`<br>[`2005.11401_lewis_retrieval_augmented_generation.md`](2005.11401_lewis_retrieval_augmented_generation.md) |
| 4 | **Pilar 1: Hybrid RAG-CAG** | `src/engine/router.py` | *Adaptive-RAG: Learning to Adapt Retrieval-Augmented LLMs through Question Complexity* (Jeong et al., 2024) | NAACL-HLT 2024 | [10.18653/v1/2024.naacl-long.389](https://doi.org/10.18653/v1/2024.naacl-long.389) | `exp-011`, `exp-019`<br>[`2401.08406_adaptive_rag_naacl.md`](2401.08406_adaptive_rag_naacl.md) |
| 5 | **Pilar 2: System-1 Decider** | `src/engine/decider.py` (`_predict_centroid`) | *Prototypical Networks for Few-shot Learning* (Snell et al., 2017) | NeurIPS 2017 | [10.48550/arxiv.1703.05175](https://doi.org/10.48550/arxiv.1703.05175) | `exp-011`, `exp-015`, `exp-017`<br>[`1703.05175_prototypical_networks_few_shot.md`](1703.05175_prototypical_networks_few_shot.md) |
| 6 | **Pilar 2: System-1 Decider** | `src/engine/react_agent.py` | *ToolKEN: Learning Mobile Tool Embeddings for Large Language Models* (Hao et al., 2023) | OpenAlex W4411700982 | Springer Data Science & Engineering | `exp-010`, `exp-011`<br>[`04_agentic_reasoning_and_csp.md`](04_agentic_reasoning_and_csp.md) |
| 7 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/tier2_semantic_gate.py` | *No Free Lunch with Guardrails* (Kumar et al., 2025) | arXiv:2504.00441 | Cornell University | `exp-008`, `exp-016`<br>[`01_guardrails_and_safety.md`](01_guardrails_and_safety.md) |
| 8 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/tier2_semantic_gate.py` | *RAG Makes Guardrails Unsafe? Investigating Robustness of Guardrails under RAG-style Contexts* (She et al., 2025) | arXiv:2510.05310 | Cornell University | `exp-008`, `exp-016`<br>[`01_guardrails_and_safety.md`](01_guardrails_and_safety.md) |
| 9 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/tier3_colang.py` | *NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications* (Rebedea et al., 2023) | arXiv:2310.10501 | NVIDIA Research | `exp-008`<br>[`01_guardrails_and_safety.md`](01_guardrails_and_safety.md) |
| 10 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/tier2_semantic_gate.py` | *Out-of-Domain Intent Detection Considering Multi-Turn Dialogue Contexts* (Lang et al., 2023) | ACL 2023 | [10.18653/v1/2023.findings-acl.588](https://doi.org/10.18653/v1/2023.findings-acl.588) | `exp-009`, `exp-016`<br>[`01_guardrails_and_safety.md`](01_guardrails_and_safety.md) |
| 11 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/tier2_semantic_gate.py` | *Few-Shot Out of Domain Intent Detection with Covariance Corrected Mahalanobis Distance* (Talur et al., 2026) | arXiv:2609.00961 | OpenAlex W7206215654 | Amazon Research<br>[`2609.00961_talur_covariance_corrected_mahalanobis.md`](2609.00961_talur_covariance_corrected_mahalanobis.md) |
| 12 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/tier2_semantic_gate.py` | *A Multi-cluster Boundary Learning Method for Out-of-Scope Intent Detection via MiniLM Embedding* (Xu et al., 2026) | arXiv:2607.07974 | USTC | One-Class Boundary<br>[`2607.07974_xu_multicluster_boundary_learning.md`](2607.07974_xu_multicluster_boundary_learning.md) |
| 13 | **Pilar 3: Cascaded Guardrails** | `src/guardrails/manager.py` | *WILDGUARD: Open One-stop Moderation Tools for Safety Risks, Jailbreaks, and Refusals of LLMs* (Han et al., 2024) | EMNLP 2024 | [10.52202/079017-0261](https://doi.org/10.52202/079017-0261) | Allen Institute for AI<br>[`2406.18495_han_wildguard_moderation.md`](2406.18495_han_wildguard_moderation.md) |
| 14 | **Pilar 4: Neuro-Symbolic CSP** | `src/engine/tools/academic_tools.py` | *On the Planning Abilities of Large Language Models: A Critical Investigation* (Valmeekam et al., 2023) | NeurIPS 2023 | [10.52202/075280-3320](https://doi.org/10.52202/075280-3320) | `exp-003`, `exp-020`<br>[`2302.06706_valmeekam_planning_limitations_llm.md`](2302.06706_valmeekam_planning_limitations_llm.md) |
| 15 | **Pilar 4: Neuro-Symbolic CSP** | `src/engine/tools/academic_tools.py` | *Neurosymbolic AI: The 3rd Wave* (d'Avila Garcez & Lamb, 2023) | Artificial Intelligence Review (Springer) | [10.1007/s10462-023-10448-w](https://doi.org/10.1007/s10462-023-10448-w) | `exp-020`<br>[`2023_garcez_lamb_neurosymbolic_ai_3rd_wave.md`](2023_garcez_lamb_neurosymbolic_ai_3rd_wave.md) |
| 16 | **Pilar 4: Neuro-Symbolic CSP** | `src/engine/react_agent.py` | *ReAct: Synergizing Reasoning and Acting in Language Models* (Yao et al., 2023) | ICLR 2023 | arXiv:2210.03629 | `exp-003`, `exp-005`<br>[`04_agentic_reasoning_and_csp.md`](04_agentic_reasoning_and_csp.md) |
| 17 | **Pilar 5: Entity Linking & State** | `src/engine/memory.py` (`DenseGazetteerLinker`) | *Scalable Zero-shot Entity Linking with Dense Entity Retrieval (BLINK)* (Wu et al., 2020) | EMNLP 2020 | [10.18653/v1/2020.emnlp-main.519](https://doi.org/10.18653/v1/2020.emnlp-main.519) | `exp-019`, `exp-020`<br>[`2003.11080_wu_blink_dense_entity_linking.md`](2003.11080_wu_blink_dense_entity_linking.md) |
| 18 | **Pilar 5: Entity Linking & State** | `src/engine/memory.py` (`ConversationMemoryManager`) | *MultiWOZ - A Large-Scale Multi-Domain Wizard-of-Oz Dataset for Task-Oriented Dialogue Modelling* (Budzianowski et al., 2018) | EMNLP 2018 | [10.18653/v1/d18-1547](https://doi.org/10.18653/v1/d18-1547) | `exp-009`, `exp-019`<br>[`1810.00278_budzianowski_multiwoz_dialogue_state.md`](1810.00278_budzianowski_multiwoz_dialogue_state.md) |
| 19 | **Pilar 6: Extreme Quantization** | `scripts/evaluate_ternary_bonsai.py`<br>`src/api/server.py` | *The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits (BitNet b1.58)* (Ma, Wang, et al., 2024) | arXiv:2402.17764 (Microsoft Research) | OpenAlex W4392271821 | `exp-024`, `exp-025`<br>[`2402.17764_bitnet_b158_1bit_llm.md`](2402.17764_bitnet_b158_1bit_llm.md) |
| 20 | **Pilar 6: Extreme Quantization** | `scripts/evaluate_slm_sizing.py` | *Can Small Language Models Use What They Retrieve? An Empirical Study of Retrieval Utilization Across Model Scale* (Pandey, 2026) | arXiv:2603.11513 | OpenAlex W7135198871 | `exp-022`, `exp-024`<br>[`2603.11513_pandey_slm_retrieval_utilization.md`](2603.11513_pandey_slm_retrieval_utilization.md) |
| 21 | **Pilar 7: Academic Advising** | `src/knowledge/retriever.py` | *hoBIT: A Profile-Aware Retrieval-Augmented Chatbot for University Academic Advising* (Kim et al., 2026) | arXiv:2608.26604 | OpenAlex W7138401923 | `exp-009`, `exp-019`<br>[`03_academic_advising_chatbots.md`](03_academic_advising_chatbots.md) |
| 22 | **Pilar 7: Academic Advising** | `src/knowledge/retriever.py` | *A Locally Deployed RAG-Based Academic Advising System for Course Selection* (Li & Iwata, 2026) | arXiv:2606.02983 | OpenAlex W7132104918 | `exp-001`, `exp-007`<br>[`03_academic_advising_chatbots.md`](03_academic_advising_chatbots.md) |
| 23 | **Pilar 7: Academic Advising** | `data/courses_catalog.json` | *Building a Smart Academic Advising Chatbot with LLMs and Knowledge Graphs* (Ayman et al., 2025) | IEEE ICMISI 2025 | [10.1109/icmisi65108.2025.11115413](https://doi.org/10.1109/icmisi65108.2025.11115413) | `exp-020`<br>[`2025_ayman_smart_academic_advising_kg.md`](2025_ayman_smart_academic_advising_kg.md) |
| 24 | **Pilar 8: Empirical Evaluation** | `scripts/evaluate_cag_rag_hybrid.py`<br>`src/evaluation/metrics.py` | *RAGAs: Automated Evaluation of Retrieval Augmented Generation* (Es et al., 2024) | EACL 2024 | [10.18653/v1/2024.eacl-demo.16](https://doi.org/10.18653/v1/2024.eacl-demo.16) | `exp-001`, `exp-025`<br>[`2309.15217_ragas_automated_evaluation.md`](2309.15217_ragas_automated_evaluation.md) |
| 25 | **Pilar 8: Empirical Evaluation** | `src/evaluation/metrics.py` (`calculate_bertscore`) | *BERTScore: Evaluating Text Generation with BERT* (Zhang et al., 2020) | ICLR 2020 | [10.48550/arxiv.1904.09675](https://doi.org/10.48550/arxiv.1904.09675) | `exp-001`, `exp-025`<br>[`1904.09675_bertscore_evaluation.md`](1904.09675_bertscore_evaluation.md) |
| 26 | **Pilar 1: Hybrid RAG-CAG** | `src/knowledge/hyde_generator.py`<br>`src/knowledge/retriever.py` | *Precise Zero-Shot Dense Retrieval without Relevance Labels (HyDE)* (Gao et al., 2023) | ACL 2023 | [10.18653/v1/2023.acl-long.99](https://doi.org/10.18653/v1/2023.acl-long.99) | `exp-032`<br>[`2212.10496_gao_precise_zero_shot_dense_retrieval_hyde.md`](2212.10496_gao_precise_zero_shot_dense_retrieval_hyde.md) |

---

## 🧭 Posisi Literatur 2025–2026 untuk Arah Riset

Tabel ini memetakan paper terbaru ke pilar arsitektur dan keputusan riset yang diambil, agar Bab 2 tidak sekadar daftar paper.

| Paper | Pilar | Posisi dalam Tesis | Keputusan |
|---|---|---|---|
| *Retrieval-Augmented Generation: A Comprehensive Survey...* (Sharma, 2025) | Pilar 1 | Payung taksonomi RAG: arsitektur, enhancement, robustness, adaptive retrieval | Menjadi kerangka Bab 2; bukan implementasi baru |
| *Agentic RAG: A Survey on Agentic RAG* (Singh et al., 2025) | Pilar 2 | Jev + tool deterministik sebagai orkestrasi agentic-ringan | Diposisikan sebagai mekanisme, bukan klaim model baru |
| *Is Agentic RAG Worth It?* (Ferrazzi et al., 2026) | Pilar 8 | Evaluasi biaya, latensi, dan kompleksitas pipeline | Menjadi acuan metrik cost-aware |
| *Long Context vs. RAG for LLMs* (Li et al., 2025) | Pilar 1 | CAG full-context vs RAG top-k | CAG penuh hanya jika cache hit dan biaya terbukti |
| *GraphRAG Survey* (Zhang et al., 2025) | Pilar 4 | Graph retrieval multi-hop untuk prasyarat | CSP deterministik dipertahankan; GraphRAG future work |
| *RAG in the Agentic Era* (Tang et al., 2026) | Pilar 1/2 | Lifecycle RAG + orkestrasi agen | Menjadi posisi literatur terbaru |
| *RAG Evaluation Survey* (Gan et al., 2025) | Pilar 8 | Metrik retrieval, faithfulness, biaya, latensi | Menjadi acuan evaluasi Bab 3/4 |
| *Stronger Baselines for RAG with Long-Context LMs* (Laitenberger et al., 2025) | Pilar 1 | Baseline dense top-3 yang sederhana | Menjadi kontrol; kompleksitas harus terbukti |
| *Self-RAG* (Asai et al., 2023) | Pilar 3 | Retrieval on-demand + self-critique | Future work; guardrails saat ini menangani refusal |
| *Corrective RAG (CRAG)* (Yan et al., 2024) | Pilar 3 | Retrieval evaluator + aksi koreksi | Future work; Tier 2/4 sudah menangani fallback |
| *Ignore Previous Prompt* (Perez & Ribeiro, 2022) | Pilar 3 | Taksonomi serangan prompt injection: goal hijacking dan prompt leaking | Dasar ancaman Tier 1/Tier 2; pola instruksi-pengganti diuji secara semantik |

---

## 🔬 Ringkasan Analitis: Solusi Rekayasa terhadap 3 Dilema Kritis

### 1. Dilema Keamanan Guardrails: Teorema "No Free Lunch with Guardrails"
Literatur (terutama **Kumar et al., 2025** dan **She et al., 2025**) membuktikan secara matematis bahwa tidak ada *single semantic boundary* yang dapat sekaligus memblokir 100% prompt injection/pengerjaan PR dan meloloskan 100% kueri mahasiswa berslang. Solusi FTMM COMPASS:
- **Tier 1 (0 ms)**: Sanitasi sintaks murni (SQL injection diskrit).
- **Tier 2 (<35 ms)**: Gating semantik dual-centroid kontinu dengan margin terkalibrasi.
- **Tier 3**: NeMo Colang programmable flows.
- **Tier 4**: Parameter rails untuk validasi fisik (semester 1–8, SKS $\le 24$).

### 2. Dilema Halusinasi Perencanaan Studi: Teorema "LLMs Cannot Plan"
Paper **Valmeekam et al. (NeurIPS 2023)** dan **Garcez & Lamb (2023)** membuktikan bahwa LLM generatif murni gagal mematuhi kendala kombinatorial kurikulum. Solusi FTMM COMPASS:
- Mengganti perencanaan generatif bebas dengan **Neuro-Symbolic CSP Solver**: Model neural hanya mengekstrak preferensi minat, sedangkan alokasi mata kuliah 144 SKS diselesaikan secara deterministik oleh algoritma *backtracking DAG with constraint propagation*.

### 3. Dilema Efisiensi Hardware Laptop: Zero-Swapping Invariant di WSL2
Paper **BitNet b1.58 (Ma et al., 2024)** dan **Pandey (2026)** memvalidasi bahwa model skala 3B–4B terkuantisasi ekstrem merupakan *sweet spot* optimal:
- Model Native Ternary **Bonsai 4B (PQ2_0)** meraih 98.0% keberhasilan eksekusi alat dengan konsumsi VRAM hanya 3.015 MiB, menyisakan ruang VRAM yang aman pada GPU RTX 5050 (8GB) dan menjamin nol memory swapping di WSL2.
