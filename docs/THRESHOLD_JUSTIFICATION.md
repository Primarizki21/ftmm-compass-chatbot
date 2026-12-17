# Threshold Justification Registry

Internal audit record for every numeric decision threshold on the production `/api/v1/chat` and `/api/v1/chat/stream` path. The paper reports these thresholds as calibrated operating points; the evidence status below is kept inside the repository for audit. No per-value provenance comments are placed in source code; modules that own tunable thresholds carry a one-line module docstring pointing here, and unvalidated auxiliary thresholds are named constants.

## Calibrated decision thresholds

| Component | Parameter | Value | Handler location | Evidence | Status |
|---|---|---:|---|---|---|
| Tier 2 gate | `academic_threshold` | 0.25 | `src/guardrails/tier2_semantic_gate.py` | Exp-058 5-fold CV | calibrated |
| Tier 2 gate | `margin` | 0.01 | `src/guardrails/tier2_semantic_gate.py` | Exp-058 5-fold CV | calibrated |
| Tier 2 gate | `ADVERSARIAL_OOD_THRESHOLD` | 0.55 | `src/guardrails/tier2_semantic_gate.py` | Exp-058 5-fold CV (tie with production) | calibrated |
| Tier 2 gate | `ADVERSARIAL_ACADEMIC_FLOOR` | 0.15 | `src/guardrails/tier2_semantic_gate.py` | Exp-058 5-fold CV | calibrated |
| Tier 2 gate | `task_threshold` | 0.10 | `src/guardrails/tier2_semantic_gate.py` | Exp-058 5-fold CV (tie with production, proximity tie-break) | calibrated |
| Tier 2 anchors | 38 academic + 25 OOD anchors, task hyperplane | v7 cache | `data/guardrails_centroids_v7.npz` (gitignored) | Exp-058 leave-one-anchor-out max 4/778 flips | anchored, not retrained |
| Jev safety head | `JEV_SAFETY_MIN_CONFIDENCE` | 0.35 | `src/engine/jev_decider.py` | Exp-059 5-fold CV on 160 cached decisions | calibrated (same dataset) |
| Retrieval fallback | `COURSE_SCORE_MIN` | 0.55 | `src/engine/fallback_router.py` | Exp-043 + Exp-050 holdout (5 LOPO + 20 splits) | holdout-validated |
| Retrieval fallback | `REGULATION_SCORE_MIN` | 0.38 | `src/engine/fallback_router.py` | Exp-050 holdout | holdout-validated |
| Retrieval fallback | `SCORE_MARGIN` | 0.03 | `src/engine/fallback_router.py` | Exp-050 holdout | holdout-validated |
| Centroid decider | `min_confidence_threshold` | 0.32 | `src/engine/decider.py` | Exp-060 5-fold CV on 534 route-labeled queries | calibrated |
| Centroid decider | `margin_threshold` | 0.0 | `src/engine/decider.py` | Exp-060 5-fold CV (margin guard inactive at 0.0) | calibrated |
| Centroid decider | ambiguity score cap | 0.60 | `src/engine/decider.py` | Exp-060 5-fold CV (tie) | calibrated |
| Decider reroute probe | score `>= 0.55` for `profil_staf`/`program_studi` | 0.55 | `src/engine/decider.py` | Exp-060 grid; 0 triggers in 534-query collection | retained, unvalidated |
| Course retrieval | `k_rrf` | 10 | `src/knowledge/hybrid_retriever.py` | Exp-061 5-fold CV (selected in 5/5 folds) | calibrated |
| Course retrieval | `weight_dense` / `weight_sparse` | 1.0 / 1.0 | `src/knowledge/hybrid_retriever.py` | Exp-061 sensitivity vs literature standard (Cormack et al., 2009) | literature standard; dense-heavy weights slightly better, retained for simplicity |
| Course retrieval | `top_k` dense / hybrid | 3 / 5 | call sites | Exp-061 truncation analysis | output length, not a decision threshold |
| Regulation RAG | chunk score cutoff | 0.38 | `src/engine/unified_engine.py` (`REGULATION_CHUNK_SCORE_MIN`) | Exp-061 CV on 80 regulation queries (73.75% → 82.50% validation hit@3) | calibrated |
| Regulation RAG | `top_k` | 3 | `src/engine/unified_engine.py` | Exp-061 sensitivity (3 is near saturation under calibrated cutoff; 5 adds coverage only at 0.45) | retained |
| Normalizer | `min_word_len` / `short_word_len` | 5 / 5 | `src/engine/normalizer.py` | Exp-062 CV candidate sweep | calibrated |
| Normalizer | `short_max_dist` / `long_max_dist` | 1 / 1 | `src/engine/normalizer.py` | Exp-062 CV candidate sweep (long 2 → 1 not worse) | calibrated |
| Normalizer | `candidate_window` / `code_max_dist` | 2 / 2 | `src/engine/normalizer.py` | Exp-062 CV candidate sweep | calibrated |
| Gazetteer | `match_prodi` threshold / intent margin | 0.34 / 0.04 | `src/engine/memory.py` | Exp-062 CV (60-query noise set) | calibrated |
| Gazetteer | `normalize_program_studi` semantic fallback | 0.44 | `src/engine/tools/academic_tools.py` | Exp-062 CV | calibrated |
| Gazetteer | `match_course` threshold | 0.55 | `src/engine/memory.py` | Exp-062 CV on 37 usable queries (balanced accuracy 49.6% → 77.1%) | calibrated (small subset) |
| Gazetteer | `match_focus` threshold | 0.60 | `src/engine/memory.py` | no labeled focus-track queries | **unvalidated** |
| Memory | `is_ellipsis_or_reference` threshold | 0.70 | `src/engine/memory.py` | proxy labels inconsistent; `sims[0] > sims[1]` dominates | **unvalidated** |
| Personal intent router | `threshold` | 0.67 | `src/engine/tools/personal_tools.py` | Exp-063 5-fold CV on 120 author-constructed queries | calibrated (author-constructed) |
| Personal intent router | `contrast_margin` | 0.06 | `src/engine/tools/personal_tools.py` | Exp-063 5-fold CV | calibrated (author-constructed) |
| Personal intent router | `margin_threshold` | 0.02 | `src/engine/tools/personal_tools.py` | Exp-063 5-fold CV (tie) | calibrated (author-constructed) |
| Chitchat bypass | `PURE_CHITCHAT_CONFIDENCE` | 0.50 | `src/engine/unified_engine.py` | no labelled calibration set; sync and stream call sites share the constant | **unvalidated** |
| Academic tool course-name fallback | `COURSE_NAME_TOKEN_MATCH_MIN` | 0.5 | `src/engine/tools/academic_tools.py` | deterministic token-overlap heuristic, no calibration data | **unvalidated** |
| Academic tool prerequisite check | `PREREQ_TOKEN_OVERLAP_MIN` | 0.5 | `src/engine/tools/academic_tools.py` | deterministic token-overlap heuristic, no calibration data | **unvalidated** |

## Rule-derived constants (not tuned)

Direct wording from academic regulations or curriculum rules; change only when the regulation changes:

- Planner and tool bounds: semester 1–8, load 1–24 SKS, IPS tiers 24/20/18/15 credits, target 144 SKS, semester parity.
- Tier 4 rail bounds: IPS 0.00–4.00, semester 1–8, SKS 1–24.
- Fact-recall scoring weights in the evaluation protocol (0.35 / 0.25 / 0.20 / 0.20) are metric definitions, not runtime thresholds.
- Tier 1 regex patterns: deterministic syntax rules.

## Operational defaults (consistency audit)

Not calibrated; documented so deployments agree:

| Setting | Value | Source | Consistency note |
|---|---:|---|---|
| Session TTL | 7200 s | `DEFAULT_TTL_SECONDS` (`src/engine/memory.py`) | matches docs; no env override |
| Sliding window | 6 turns (12 messages) | `DEFAULT_MAX_WINDOW_TURNS` (`src/engine/memory.py`) | used by sync and stream paths |
| Jev timeout | 3.0 s | `JEV_TIMEOUT_SECONDS` default; `.env.example` 3.0 | consistent |
| SQLite connect timeout | 10.0 s | `src/engine/memory.py` | hardcoded, one call site |
| OpenCode request timeout | 60 s | `OPENCODE_TIMEOUT_SECONDS`; `.env.example` 60 | consistent |
| Queue wait | 10.0 s | `MAX_QUEUE_WAIT_SECONDS`; `.env.example` 10.0 | consistent |
| Ollama context / predict | 2048 / 256 | `.env.example`; `DEFAULT_NUM_CTX`; per-route `num_predict` overrides 256–1536 | intentional per-route generation budgets |

## Out of scope (not on production path)

- HyDE gate `0.58 / 0.040` in `System1Decider.should_use_hyde` (no production call site; Exp-032 negative result; kept as legacy/ablation, docstring aligned in the calibration change).
- NeMo Tier 3 rails, Tier 4 ablation rail, Hybrid/Pure ablation generator options.

## Exceptions and residual risk

- `match_focus`, ellipsis threshold, and reroute probe `0.55` lack labeled holdout evidence and are explicitly marked unvalidated; they should be calibrated when labeled data exists.
- `PURE_CHITCHAT_CONFIDENCE`, `COURSE_NAME_TOKEN_MATCH_MIN`, and `PREREQ_TOKEN_OVERLAP_MIN` are deterministic fallback thresholds without calibration data; they are marked unvalidated and kept as named constants.
- Tier 2 anchors and task hyperplane are fixed during threshold selection (Exp-058); only scalar thresholds are holdout-selected.
- Personal router thresholds are calibrated on an author-constructed dataset, not real traffic.
- Normalizer `long_max_dist = 1` may under-correct two-edit typos outside the 60-query noise set.
