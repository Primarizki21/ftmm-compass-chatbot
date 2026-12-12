# Literature Index — PDF & Agent-Readable Markdown

Index tunggal untuk seluruh paper di `papers/`. Setiap baris menautkan
Markdown yang mudah dibaca agen dan PDF aslinya.

## Workflow: menambah paper baru

1. Simpan PDF ke `papers/<id>_<slug>.pdf` (contoh: `2501.09136_agentic_rag_survey.pdf`).
2. Konversi PDF menjadi Markdown:

   ```bash
   uv run python papers/extract_paper_to_md.py papers/<nama_file>.pdf
   # atau seluruh PDF di papers/:
   uv run python papers/extract_paper_to_md.py --all-in-papers
   ```

3. Periksa `title` dan `author` di frontmatter Markdown; koreksi jika ekstraksi meleset.
4. Regenerasi index ini:

   ```bash
   uv run python papers/build_literature_index.py
   ```

5. Tambahkan entri 5 kolom ke `data/ground_truth/literatur.json`
   (`judul`, `penulis`, `tahun`, `abstrak`, `artinya untuk project ini`).
6. Jika paper memperkuat pilar arsitektur, tambahkan baris ke matriks di `papers/README.md`.

Catatan: PDF binary di-gitignore; Markdown, index, dan script di
`papers/` di-track agar agen punya lapisan yang bisa dibaca.

**Status:** 71 paper — 45 PDF+MD, 10 MD-only, 16 PDF-only.

| # | Paper (MD) | PDF | Judul | Penulis | Tahun | Status |
|---:|---|---|---|---|---:|---|
| 1 | [01_guardrails_and_safety](01_guardrails_and_safety.md) | - | Pilar 1: Guardrails, Safety Boundary & Intent Disambiguation | - | - | MD only |
| 2 | [02_rag_vs_cag_hybrid](02_rag_vs_cag_hybrid.md) | - | Pilar 2: Hybrid RAG-CAG Architecture (Retrieval vs Context Caching) | - | - | MD only |
| 3 | [03_academic_advising_chatbots](03_academic_advising_chatbots.md) | - | Pilar 3: Academic Advising & Profile-Aware Educational Chatbots | - | - | MD only |
| 4 | [04_agentic_reasoning_and_csp](04_agentic_reasoning_and_csp.md) | - | Pilar 4: Agentic Reasoning & Neuro-Symbolic CSP Degree Planner | - | - | MD only |
| 5 | [05_dense_entity_linking_and_memory](05_dense_entity_linking_and_memory.md) | - | Pilar 5: Dense Entity Linking & Dialogue State Tracking | - | - | MD only |
| 6 | [06_extreme_quantization_and_slm](06_extreme_quantization_and_slm.md) | - | Pilar 6: Extreme Low-Resource Quantization & Small Language Models | - | - | MD only |
| 7 | [07_rag_evaluation_metrics](07_rag_evaluation_metrics.md) | - | Pilar 7 & 8: Multi-Dimensional Evaluation & Ground Truth Alignment | - | - | MD only |
| 8 | - | [PDF](1-s2.0-S246822762500119X-main.pdf) | - | - | - | PDF only |
| 9 | [1703.05175_prototypical_networks_few_shot](1703.05175_prototypical_networks_few_shot.md) | [PDF](1703.05175_prototypical_networks_few_shot.pdf) | Prototypical Networks for Few-shot Learning | - | 2017 | PDF + MD |
| 10 | [1810.00278_budzianowski_multiwoz_dialogue_state](1810.00278_budzianowski_multiwoz_dialogue_state.md) | [PDF](1810.00278_budzianowski_multiwoz_dialogue_state.pdf) | MultiWOZ - A Large-Scale Multi-Domain Wizard-of-Oz Dataset for Task-Oriented Dialogue Modelling | - | 2018 | PDF + MD |
| 11 | [1904.09675_bertscore_evaluation](1904.09675_bertscore_evaluation.md) | [PDF](1904.09675_bertscore_evaluation.pdf) | BERTScore: Evaluating Text Generation with BERT | - | 2019 | PDF + MD |
| 12 | [2003.11080_wu_blink_dense_entity_linking](2003.11080_wu_blink_dense_entity_linking.md) | [PDF](2003.11080_wu_blink_dense_entity_linking.pdf) | Scalable Zero-shot Entity Linking with Dense Entity Retrieval | - | 2020 | PDF + MD |
| 13 | [2005.11401_lewis_retrieval_augmented_generation](2005.11401_lewis_retrieval_augmented_generation.md) | [PDF](2005.11401_lewis_retrieval_augmented_generation.pdf) | Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks | - | 2020 | PDF + MD |
| 14 | - | [PDF](2012.05876_garcez_lamb_neurosymbolic_ai_3rd_wave.pdf) | - | - | 2020 | PDF only |
| 15 | - | [PDF](2022.naacl-srw.7.pdf) | - | - | 2022 | PDF only |
| 16 | - | [PDF](2023.emnlp-demo.40.pdf) | - | - | 2023 | PDF only |
| 17 | [2023_garcez_lamb_neurosymbolic_ai_3rd_wave](2023_garcez_lamb_neurosymbolic_ai_3rd_wave.md) | - | Neurosymbolic AI: the 3rd wave | - | 2023 | MD only |
| 18 | [2025.emnlp-main.1656_stronger_baselines_rag](2025.emnlp-main.1656_stronger_baselines_rag.md) | [PDF](2025.emnlp-main.1656_stronger_baselines_rag.pdf) | Stronger Baselines for Retrieval-Augmented Generation with Long-Context Language Models | Alex Laitenberger; Christopher D. Manning; Nelson F. Liu | 2025 | PDF + MD |
| 19 | [2025_ayman_smart_academic_advising_kg](2025_ayman_smart_academic_advising_kg.md) | - | Building a Smart Academic Advising Chatbot with LLMs and Knowledge Graphs: A Case Study at Nile University | - | 2025 | MD only |
| 20 | [2210.03629_react_reasoning_and_acting](2210.03629_react_reasoning_and_acting.md) | [PDF](2210.03629_react_reasoning_and_acting.pdf) | Published as a conference paper at ICLR 2023 | - | 2022 | PDF + MD |
| 21 | [2211.09527_ignore_previous_prompt](2211.09527_ignore_previous_prompt.md) | [PDF](2211.09527_ignore_previous_prompt.pdf) | Ignore Previous Prompt: Attack Techniques for Language Models | Fábio Perez; Ian Ribeiro | 2022 | PDF + MD |
| 22 | [2212.10496_gao_precise_zero_shot_dense_retrieval_hyde](2212.10496_gao_precise_zero_shot_dense_retrieval_hyde.md) | [PDF](2212.10496_gao_precise_zero_shot_dense_retrieval_hyde.pdf) | Precise Zero-Shot Dense Retrieval without Relevance Labels | - | 2022 | PDF + MD |
| 23 | [2302.06706_valmeekam_planning_limitations_llm](2302.06706_valmeekam_planning_limitations_llm.md) | [PDF](2302.06706_valmeekam_planning_limitations_llm.pdf) | On the Planning Abilities of Large Language Models - A Critical Investigation | - | 2023 | PDF + MD |
| 24 | [2305.03237_multiturn_ood_intent_detection](2305.03237_multiturn_ood_intent_detection.md) | [PDF](2305.03237_multiturn_ood_intent_detection.pdf) | Out-of-Domain Intent Detection Considering Multi-Turn | - | 2023 | PDF + MD |
| 25 | [2309.15217_ragas_automated_evaluation](2309.15217_ragas_automated_evaluation.md) | [PDF](2309.15217_ragas_automated_evaluation.pdf) | RAGAs: Automated Evaluation of Retrieval Augmented Generation | - | 2023 | PDF + MD |
| 26 | [2310.10501_nemo_guardrails](2310.10501_nemo_guardrails.md) | [PDF](2310.10501_nemo_guardrails.pdf) | NeMo Guardrails: A Toolkit for Controllable and Safe | - | 2023 | PDF + MD |
| 27 | [2310.11511_self_rag](2310.11511_self_rag.md) | [PDF](2310.11511_self_rag.pdf) | Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection | Akari Asai; Zeqiu Wu; Yizhong Wang; Avirup Sil; Hannaneh Hajishirzi | 2023 | PDF + MD |
| 28 | [2401.08406_adaptive_rag_naacl](2401.08406_adaptive_rag_naacl.md) | - | Adaptive-RAG: Learning to Adapt Retrieval-Augmented Large Language Models through Question Complexity | - | 2024 | MD only |
| 29 | [2401.15884_corrective_rag](2401.15884_corrective_rag.md) | [PDF](2401.15884_corrective_rag.pdf) | Corrective Retrieval Augmented Generation | Shi-Qi Yan; Jia-Chen Gu; Yun Zhu; Zhen-Hua Ling | 2024 | PDF + MD |
| 30 | [2402.17764_bitnet_b158_1bit_llm](2402.17764_bitnet_b158_1bit_llm.md) | [PDF](2402.17764_bitnet_b158_1bit_llm.pdf) | The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits | - | 2024 | PDF + MD |
| 31 | - | [PDF](2403.14403_adaptive_rag_naacl.pdf) | - | - | 2024 | PDF only |
| 32 | [2406.18495_han_wildguard_moderation](2406.18495_han_wildguard_moderation.md) | [PDF](2406.18495_han_wildguard_moderation.pdf) | WILDGUARD: Open One-stop Moderation Tools for Safety Risks, Jailbreaks, and Refusals of LLMs | - | 2024 | PDF + MD |
| 33 | - | [PDF](2412.07420v1.pdf) | - | - | 2024 | PDF only |
| 34 | [2412.15605_dont_do_rag_cag](2412.15605_dont_do_rag_cag.md) | [PDF](2412.15605_dont_do_rag_cag.pdf) | arXiv:2412.15605v2  [cs.CL]  23 Feb 2025 | - | 2024 | PDF + MD |
| 35 | [2501.01880_long_context_vs_rag](2501.01880_long_context_vs_rag.md) | [PDF](2501.01880_long_context_vs_rag.pdf) | Long Context vs. RAG for LLMs: An Evaluation and Revisits | Xinze Li; Yixin Cao; Yubo Ma; Aixin Sun | 2025 | PDF + MD |
| 36 | [2501.09136_agentic_rag_survey](2501.09136_agentic_rag_survey.md) | [PDF](2501.09136_agentic_rag_survey.pdf) | Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG | Aditi Singh; Abul Ehtesham; Saket Kumar; Tala Talaei Khoei; Athanasios V. Vasilakos | 2025 | PDF + MD |
| 37 | [2501.13958_graphrag_survey](2501.13958_graphrag_survey.md) | [PDF](2501.13958_graphrag_survey.pdf) | A Survey of Graph Retrieval-Augmented Generation for Customized Large Language Models | Qinggang Zhang; Shengyuan Chen; Yuanchen Bei; Zheng Yuan; Huachi Zhou; Zijin Hong; Hao Chen; Yilin Xiao; Chuang Zhou; Junnan Dong; Yi Chang; Xiao Huang | 2025 | PDF + MD |
| 38 | [2504.00441_no_free_lunch_guardrails](2504.00441_no_free_lunch_guardrails.md) | [PDF](2504.00441_no_free_lunch_guardrails.pdf) | No Free Lunch with Guardrails | Divyanshu Kumar; Nitin Aravind Birur; Tanay Baswa; Sahil Agarwal; Prashanth Harshangi | 2025 | PDF + MD |
| 39 | [2504.14891_rag_evaluation_survey](2504.14891_rag_evaluation_survey.md) | [PDF](2504.14891_rag_evaluation_survey.pdf) | Retrieval Augmented Generation Evaluation in the Era of Large Language Models: A Comprehensive Survey | Aoran Gan; Hao Yu; Kai Zhang; Qi Liu; Wenyu Yan; Zhenya Huang; Shiwei Tong; Enhong Chen; Guoping Hu | 2025 | PDF + MD |
| 40 | [2506.00054_rag_comprehensive_survey](2506.00054_rag_comprehensive_survey.md) | [PDF](2506.00054_rag_comprehensive_survey.pdf) | Retrieval-Augmented Generation: A Comprehensive Survey of Architectures, Enhancements, and Robustness Frontiers | Chaitanya Sharma | 2025 | PDF + MD |
| 41 | - | [PDF](2506.05925v2.pdf) | - | - | 2025 | PDF only |
| 42 | [2510.05310_rag_makes_guardrails_unsafe](2510.05310_rag_makes_guardrails_unsafe.md) | [PDF](2510.05310_rag_makes_guardrails_unsafe.pdf) | RAG Makes Guardrails Brittle? Investigating Robustness of Guardrails under RAG-style Contexts | Yining She; Daniel W. Peterson; Marianne Menglin Liu; Vikas Upadhyay; Mohammad Hossein Chaghazardi; Eunsuk Kang; Dan Roth | 2025 | PDF + MD |
| 43 | - | [PDF](2600428.2609622.pdf) | - | - | - | PDF only |
| 44 | [2601.07711_is_agentic_rag_worth_it](2601.07711_is_agentic_rag_worth_it.md) | [PDF](2601.07711_is_agentic_rag_worth_it.pdf) | Is Agentic RAG Worth It? An Experimental Comparison of RAG Approaches | Pietro Ferrazzi; Milica Cvjeticanin; Alessio Piraccini; Davide Giannuzzi | 2026 | PDF + MD |
| 45 | [2603.11513_pandey_slm_retrieval_utilization](2603.11513_pandey_slm_retrieval_utilization.md) | [PDF](2603.11513_pandey_slm_retrieval_utilization.pdf) | Can Small Language Models Use What They Retrieve? An Empirical Study of Retrieval Utilization Across Model Scale | - | 2026 | PDF + MD |
| 46 | [2603.14173v1](2603.14173v1.md) | [PDF](2603.14173v1.pdf) | Hybrid Intent-Aware Personalization with Machine Learning and RAG-Enabled Large Language Models for Financial Services Marketing | Akhil Chandra Shanivendra | 2026 | PDF + MD |
| 47 | [2606.02983_local_rag_academic_advising](2606.02983_local_rag_academic_advising.md) | [PDF](2606.02983_local_rag_academic_advising.pdf) | Article | yaog | 2026 | PDF + MD |
| 48 | [2607.07974_xu_multicluster_boundary_learning](2607.07974_xu_multicluster_boundary_learning.md) | [PDF](2607.07974_xu_multicluster_boundary_learning.pdf) | A Multi-cluster Boundary Learning Method for Out-of-Scope Intent Detection via MiniLM Embedding | Yihong Xu, Mingyu Kang, Linyuan Lü | 2026 | PDF + MD |
| 49 | [2608.26604_hobit_profile_aware_advising](2608.26604_hobit_profile_aware_advising.md) | [PDF](2608.26604_hobit_profile_aware_advising.pdf) | hoBIT: A Profile-Aware Retrieval-Augmented Chatbot for University Academic Advising | Yoonseo Kim; Seongmin Lee; Joongheon Kim; SeongKu Kang | 2026 | PDF + MD |
| 50 | [2609.00961_talur_covariance_corrected_mahalanobis](2609.00961_talur_covariance_corrected_mahalanobis.md) | [PDF](2609.00961_talur_covariance_corrected_mahalanobis.pdf) | Few-Shot Out of Domain Intent Detection with Covariance Corrected Mahalanobis Distance | Jayasimha Talur, Oleg Smirnov, Paul Missault | 2026 | PDF + MD |
| 51 | [2611.30181_rag_agentic_era_survey](2611.30181_rag_agentic_era_survey.md) | [PDF](2611.30181_rag_agentic_era_survey.pdf) | Retrieval-Augmented Generation in the Agentic Era: Tradition, Present, and Prospect | Chenming Tang; Haolin Li; Yiran Li; Zixian Yang; Lizhu Zhai; Rui Sun; Qizhou Huang; Yunfang Wu | 2026 | PDF + MD |
| 52 | - | [PDF](3701716.3715490.pdf) | - | - | - | PDF only |
| 53 | - | [PDF](3707+-+Surya+3789-3798.pdf) | - | - | - | PDF only |
| 54 | - | [PDF](3743049.3748572.pdf) | - | - | - | PDF only |
| 55 | - | [PDF](Cache_Augmented_Generation_in_Large_Language_Models__Evaluating_Latency__Accuracy__and_Scalability_Through_Experimental_Data_and_Community_Discourse.pdf) | - | - | - | PDF only |
| 56 | - | [PDF](ETASR_16326.pdf) | - | - | - | PDF only |
| 57 | [Enhancing Intent Classifier Training with Large Language Model-generated Data](Enhancing Intent Classifier Training with Large Language Model-generated Data.md) | [PDF](Enhancing Intent Classifier Training with Large Language Model-generated Data.pdf) | Enhancing Intent Classifier Training with Large Language Model-generated Data | - | - | PDF + MD |
| 58 | - | [PDF](Fast Intent Classification for LLM Routing via Statistical Analysis of Representations.pdf) | - | - | - | PDF only |
| 59 | [antico2024unimib](antico2024unimib.md) | [PDF](antico2024unimib.pdf) | Unimib Assistant: designing a student-friendly RAG-based | Can Koyu | 2024 | PDF + MD |
| 60 | [ayman2025advising](ayman2025advising.md) | [PDF](ayman2025advising.pdf) | Building a Smart Academic Advising Chatbot with | - | 2025 | PDF + MD |
| 61 | - | [PDF](bilingual_academic_advising_chatbot_ijacsa_2022.pdf) | - | - | 2022 | PDF only |
| 62 | [cormack2009rrf](cormack2009rrf.md) | [PDF](cormack2009rrf.pdf) | sigir_main.dvi | - | - | PDF + MD |
| 63 | - | [PDF](evitafitri,+14_5916_Production+(pp+352+-360).pdf) | - | - | - | PDF only |
| 64 | [fan2024ragsurvey](fan2024ragsurvey.md) | [PDF](fan2024ragsurvey.pdf) | A Survey on RAG Meeting LLMs: Towards Retrieval-Augmented Large Language Models | Wenqi Fan, Yujuan Ding, Liangbo Ning, Shijie Wang, Hengyun Li, Dawei Yin, Tat-Seng Chua, and Qing Li | 2024 | PDF + MD |
| 65 | [guntoro2020aiml](guntoro2020aiml.md) | [PDF](guntoro2020aiml.pdf) | Template Jurnal IJCCS | Paholo Iman Prakoso | 2020 | PDF + MD |
| 66 | [huang2026ragsurvey](huang2026ragsurvey.md) | [PDF](huang2026ragsurvey.pdf) | The Survey of Retrieval-Augmented Text Generation in Large Language Models | - | 2026 | PDF + MD |
| 67 | [johnson2021faiss](johnson2021faiss.md) | [PDF](johnson2021faiss.pdf) | Billion-scale similarity search with GPUs | - | 2021 | PDF + MD |
| 68 | [liang2025reasoningrag](liang2025reasoningrag.md) | [PDF](liang2025reasoningrag.pdf) | Proceedings of the 14th International Joint Conference on Natural Language Processing and the 4th Conference of the Asia-Pacific Chapter of the Association for | - | 2025 | PDF + MD |
| 69 | [liu2023geval](liu2023geval.md) | [PDF](liu2023geval.pdf) | Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing, pages 2511–2522 | - | 2023 | PDF + MD |
| 70 | [nguyen2025urag](nguyen2025urag.md) | [PDF](nguyen2025urag.pdf) | URAG: Implementing a Unified Hybrid RAG for | - | 2025 | PDF + MD |
| 71 | [thakur2021beir](thakur2021beir.md) | [PDF](thakur2021beir.pdf) | BEIR: A Heterogeneous Benchmark for Zero-shot | - | 2021 | PDF + MD |
