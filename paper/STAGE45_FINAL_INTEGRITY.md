# Stage 4.5 Final Integrity Check (15 Dec 2026)

Fresh from-scratch pass on the committed artifact (worktree at HEAD `e076b77`,
which includes Stage 4′ commit `d2913e2` plus the parallel session's exp-054
snapshot work). Stage 2.5 conclusions were not reused; every check below was
recomputed this round.

## Verdict: PASS (conditional on disclosed limitations)

One defect was found and fixed inside this round (see Abstract length), then
re-verified. No unresolved must-fix defect remains known.

## Deterministic checks (recomputed)

| Check | Result |
|---|---|
| Bib entries / unique | 34 / 34, no duplicates |
| In-text citations | 64 cites, 34 unique; missing 0; orphan bibliography entries 0 |
| Entries with DOI field | 29; the 5 without are published-venue entries (ICLR/NeurIPS) whose arXiv DOI identifiers were removed at Stage 4 — no DOI was fabricated this pipeline |
| Preprint-only entries (arXiv DOI, no published venue) | 7/34 (20.6%), within the guide's one-third limit |
| Entries from 2020 or earlier | 4 (2009 RRF, 2017 Prototypical Networks, 2020 RAG, 2020 BERTScore) — method/metric foundations, within guide count guidance |
| Undefined `\ref` targets | 0 |
| Unreferenced labels | `sec:conclusion`, `sec:related` only (section labels, not tables/figures) — every table label is now referenced, including `tab:multiturn` |
| Build (`make pdf`, committed tree) | PASS, 28 pages, 0 fatal lines, 0 undefined references, 0 `??` in PDF text |
| Forbidden strings (`exp-NNN`, `Tabel`, `Gambar`, `Kata kunci`) | 0 in `.tex` and PDF |

### Abstract length — defect found and fixed this round

Fresh count on the committed tree at pass start: **335 words** (guide limit
250), inflated by Stage 4 additions. The abstract was trimmed in the main
tree (qualifications and multi-turn finding retained in shorter form) and
recounted at **237 words** with the same counter (pre-revision baseline 245
by the same method). Build re-verified clean after the trim.

## Reported-data checks (recomputed from artifacts)

| Claim | Recomputation | Status |
|---|---|---|
| Routing 448/449 (99.78%) | Counted from exp-046 raw traces (`decider_route == expected_route`): 448/449 | Consistent |
| Multi-turn PI 0/20, HW 0/20, AM 15/20, overall 25.00% | Read from exp-053 `benchmark_results.json`, matches `tab:multiturn` | Consistent |
| Narrowings from Stage 2.5/3′ present in final text | Garcez scoped to survey account (`02-related-works.tex:35`), RAGAs clause (`05-discussion.tex:30`), G-Eval clause (`05-discussion.tex:30`) greps hit | Present |
| Abstract numbers vs Results | All abstract figures (99.78%, Hit@3 99.73%, 369/449, 49.17/44.32, ASR 5.00%, 0/40 multi-turn) appear identically in Results/Discussion | Consistent |

## AI Research Failure Mode Checklist (fresh verdicts)

| Mode | Verdict | Evidence |
|---|---|---|
| 1 Citation hallucination | No evidence | 34/34 entries traced to a local full text, publisher record, or OpenAlex resolution across Stages 2.5/3′; claim support assessed for all 34 (Stage 2.5 fix-round), 18 narrowings now present in final text. Residual: 3 verdicts rest on 40-line local summaries (`lewis2020rag`, `jeong2024adaptiverag`, `garcez2023neuro`) — visible unknown, carried as limitation-grade risk, not a detected fabrication |
| 2 Implementation bug | Bounded | Headline-producing paths re-traced this round (below); known planner bug from Stage 3 is fixed and regression-tested. Full code audit NOT performed |
| 3 Hallucinated results | No evidence | Headline numbers recomputed from raw artifacts this round (exp-046 count, exp-053 aggregates) match the manuscript exactly |
| 4 Bug-as-insight | No evidence | Residual KLT301 error and in-sample calibration remain framed as limitations in Discussion (MF1 qualification now also in Abstract/Conclusion) |
| 5 Shortcut reliance | Disclosed | Partly in-sample calibration stated in Abstract, Discussion, and Conclusion; only fallback thresholds claim holdout validation |
| 6 Methodology fabrication | Bounded support | Load-bearing Methods mechanisms traced to code symbols this round: single shared embedding (`UnifiedChatEngine._embed_once`, `unified_engine.py:92`), one-call route+safety decision (`JevDecisionClient.decide`, `jev_decider.py:133`), deterministic planner + IPS caps (`academic_tools.py:269,296`), static refusal templates (`unified_engine.py:26,30`). Audit covers these four mechanisms and the number-producing scripts' inputs; it is not a line-by-line code audit |
| 7 Frame-lock | No evidence | Generator-as-renderer and Jev-as-black-box framing is consistent after Stage 4′ Methods wording; scope guard documented in manuscript and repo |

## Declared denominators and unknown states

- Reference population: 34/34 entries assessed (complete).
- Claim-support population: 34/34 assessed; 3 at local-summary evidence level (unknown state above).
- Number population: every percentage/count in Abstract traced (complete for abstract; Results tables spot-recomputed, not cell-by-cell re-derived).
- Code-audit population: 4 headline mechanisms + 3 experiment artifact sets; remainder unknown.
- 100% applies only to the named complete populations above.

## Terminal resolution

PASS (conditional). The conditions are the recorded limitations in the
manuscript itself (partly in-sample calibration, synthetic attacks, single
faculty/generator, no human evaluation, summary-level evidence for 3
references, templated multi-turn dialogues). Proceed to Stage 5 FINALIZE.
