# Stage 2.5 Integrity Check — Pre-Review (14 Dec 2026)

Scope: whole manuscript (`paper/sections/*.tex`, 9,262 words, 26 pages), `paper/refs.bib`
(34 entries), headline numbers vs `docs/EXPERIMENT_LEDGER.md`, local full texts in `papers/`
(61 PDFs). Read-only stage: no manuscript edits were made. Target profile: `reference.docx`
congeneric (venue not yet locked, per author decision Q2).

## Verdict: FAIL (partial) — fixable blockers below, no fabricated results found

Pipeline rule: continuation past a non-PASS Stage 2.5 requires an explicit recorded
user decision on the unresolved items. This report is that record.

## Deterministic checks (scripted, this run)

| Check | Result |
|---|---|
| Bib entries / unique keys | 34 / 34 (no duplicates) |
| In-text citations | 64 cites, 34 unique |
| Missing from bib | 0 |
| Orphan entries (never cited) | 0 |
| Entries without DOI field | 0 |
| OpenAlex DOI resolve | 32/34 resolved; unresolved: `lewis2020rag` (ACM proceedings DOI 10.5555/…), `lang2024ood` (ACL Anthology DOI) — both real venues, local PDFs present |
| LaTeX build (`make pdf`) | PASS, 26 pages, 0 fatal (`! `) lines, 0 undefined refs, 0 `??` in PDF text |
| Undefined `\ref` targets | 0 |
| Forbidden strings (`exp-NNN`, `Tabel`, `Gambar`, `Kata kunci`) | 0 in `.tex` and PDF |
| Entries older than 5 years (>2020) | 4 (`lewis2020rag`, `cormack2009rrf`, `snell2017proto`, `zhang2020bertscore`) — within guide max of 5, all method/metric foundations |
| arXiv DOI entries | **12/34 (35%) — exceeds guide limit <1/3** (Blocker B1) |
| Unreferenced table label | `tab:embed-ablation` (04-result.tex) never `\ref`-ed in text (Blocker B2) |
| Cited-once entries | 13, all in Related Works (11) or Discussion (2) — not the Introduction-only pattern the guide bans; Warning W3 |

## Metadata vs claim support (kept separate, per source-verification protocol)

- Bibliographic metadata: **verified for 32/34** via OpenAlex (title/author/year/venue/DOI);
  2 unresolved in OpenAlex but present locally (`papers/2005.11401_lewis_*.pdf`,
  `papers/2305.03237_multiturn_ood_*.pdf`) → metadata **verified (local)**.
- Claim support: Fase D verdicts from the prior audit cover 11 entries
  (`REFERENCE_AUDIT.md:112-117`). This stage additionally spot-checked the two entries the
  audit itself left unfinished:
  - `she2025ragunsafe` — manuscript claims retrieved context can shift guardrail decisions
    (`01-introduction.tex:9`, `02-related-works.tex:20`); source abstract reports benign
    RAG context flips guardrail judgments in ~11% (input) / ~8% (output) of cases →
    **supported** (upgrade from "partly").
  - `talur2026mahalanobis` — manuscript claims covariance correction stabilises the
    distance estimate with scarce examples (`02-related-works.tex:16`); source abstract
    motivates exactly this few-shot failure and fix → **supported** (upgrade from "partly").
- Remaining 21 entries: local full text exists for every one (61 PDFs in `papers/`), but
  per-claim support was **not re-verified this stage** → claim support **not verified**
  (Blocker B3). This is an evidence gap, not a detected contradiction.

## Reported-data checks (numbers traced to ledger)

| Manuscript number | Locations | Ledger trace | Status |
|---|---|---|---|
| 448/449 (99.78%) strict routing | Abstract, 04, 05 | exp-045 (`EXPERIMENT_LEDGER.md:49`), exp-046 (`:50`) | Consistent |
| Semantic similarity 0.6349 (nomic) | 04 (×4), 05 | exp-046 (`:50`, `:1536`) | Consistent |
| 0.6792 / r=0.93 (qwen3-embedding cross-check) | `04-result.tex:159`, `05-discussion.tex:30` | exp-052 (`:1705`) | Consistent; audit file does not mention exp-052 (record gap, not manuscript defect) |
| ASR 5.00% (6/120) | Abstract, 04, 05 | exp-051 (`:1679`) | Consistent |
| Jev probe 96.74% vs LLM router 91.30% | 04 | exp-049 (`:53`) | Consistent |
| 369 tool-only / 80 generator, P50 220.71 ms, Hit@3 99.73% | 04 | exp-046 (`:50`) | Consistent |

No conflicting numbers found across Abstract/Results/Discussion/Conclusion.

## Pre-submission audit findings

- **Blocker B1 — preprint ratio.** 12 entries carry arXiv DOIs (`10.48550/arXiv.…`):
  `asai2024selfrag`, `perez2022prompt`, `she2025ragunsafe`, `xu2026ood`,
  `li2025longcontext`, `snell2017proto`, `talur2026mahalanobis`, `kumar2025nofreelunch`,
  `yao2023react`, `zhang2020bertscore`, `thakur2021beir`, `antico2024unimib`.
  Several have published versions (their `.bib` even carries a journal/booktitle field
  alongside the arXiv DOI). Guide §1: cite published version where it exists; keep
  preprints under one third (currently 35.3%).
- **Blocker B2 — unreferenced table.** `tab:embed-ablation` ("Embedding latency over
  449 items…", `04-result.tex`) is never referenced by `\ref{}` in the text; guide §8
  requires every table to be referenced. (`sec:conclusion`/`sec:related` labels also
  unreferenced — harmless section labels, not tables.)
- **Blocker B3 — claim support not verified for 21/34 entries** (see above). Local full
  texts exist; the per-claim pass remains to be done.
- **Warning W1 — version mismatch.** `yan2026crag` cites the published DOI
  (10.18653/2026.findings-aacl.151) but the local full text is the arXiv version
  (arXiv:2401.15884, `papers/2401.15884_corrective_rag.pdf`). The cited claim
  ("reflection and correction over retrieval results", `02-related-works.tex:6`) is
  generic to both versions; published-version verification still pending → download list.
- **Warning W2 — acronyms.** ASR, FRR, OOD, SKS, IPS used across sections; first-use
  definitions were spot-checked in Methods and are present for the load-bearing ones
  (ASR/FRR in evaluation protocol). No redefinition conflicts found.
- **Warning W3 — cited-once entries (13).** All single citations sit in Related Works or
  Discussion, not Introduction-only as the guide bans. Author confirmation recommended
  that each earns its place (they anchor a specific Related Works sentence each).
- **Needs author confirmation:** venue still undecided (Q2) → word/page limits and
  double-blind status cannot be checked; declarations section is complete (Funding,
  Conflict of interest, Author contributions, Ethics, Data/code, Use of AI —
  `07-declarations.tex`), ethics statement ("no human participants") is consistent with
  the Q7/Q13 decision to skip human evaluation.

## AI Research Failure Mode Checklist (7 modes)

| Mode | Verdict | Evidence |
|---|---|---|
| 1 Citation hallucination | INSUFFICIENT EVIDENCE | 32/34 DOIs resolve in OpenAlex, all 34 have local PDFs; per-claim support verified for only 13/34 |
| 2 Implementation bug | INSUFFICIENT EVIDENCE | Known planner IPS bug is disclosed in-manuscript (`05-discussion.tex:20`), not hidden; experiment code not re-audited in this read-only stage |
| 3 Hallucinated results | No evidence | All headline numbers traced to ledger entries (table above) |
| 4 Bug-as-insight | No evidence | KLT301 residual explicitly framed as a limit, not a finding (`05-discussion.tex:12`) |
| 5 Shortcut reliance | Disclosed | Partly in-sample Tier 2/Jev calibration stated in Discussion (`05-discussion.tex:14`); fallback thresholds holdout-validated (exp-050) |
| 6 Methodology fabrication | INSUFFICIENT EVIDENCE | Methods descriptions match ledger-noted mechanisms (single-embed, dual-head decision); code-level re-verification out of stage scope |
| 7 Frame-lock | No evidence of lock | Research Scope Guard (generator = fixed renderer) is documented in repo and manuscript positions Jev as implementation dependency, not contribution (WRITING_GUIDE §7) |

Modes 1 and 6 INSUFFICIENT EVIDENCE block a clean PASS under pipeline rules; the
recorded user decision at this checkpoint must either (a) supply/accept the remaining
claim-verification pass, or (b) proceed with partially-unverified status carried into
Stage 3 review — never silently dropped.

## Download list for the author (title + DOI link)

Only **one** required item — every other entry already has a local PDF in `papers/`:

1. **Corrective Retrieval Augmented Generation (CRAG), published version** —
   https://doi.org/10.18653/2026.findings-aacl.151
   (local copy is arXiv:2401.15884; needed only if B3's per-claim pass should check the
   published text rather than the preprint)

Optional, only if Blocker B1 is fixed by upgrading arXiv DOIs to published versions —
published-version PDFs for: Self-RAG (arXiv:2310.11511), BEIR (arXiv:2104.08663),
BERTScore (arXiv:1904.09675), ReAct (arXiv:2210.03629), Prototypical Networks
(arXiv:1703.05175). Titles/DOIs are in `refs.bib` under the keys listed in B1.

## Addendum — Fix-round (15 Dec 2026, author decision A)

Correction to the report above: entries with a prior Fase D verdict on the live
34-entry bibliography number **10** (not 11, which included the removed
`guntoro2020aiml`), so the unverified remainder was **24**, not 21. Every
"21 entries" figure above is superseded by this addendum.

Actions completed:

1. CRAG published version downloaded by the author
   (`papers/2026.findings-aacl.151.pdf`, Findings of IJCNLP-AACL 2026, pp. 2991-3003)
   and extracted to `papers/2026.findings-aacl.151.md`. W1 closed: the cited claim
   ("correction over retrieval results", `02-related-works.tex:6`) is **supported**
   by the published text ("dynamically corrects and refines the retrieval content"),
   with the caveat that the published version restructures the mechanism into a
   multi-evaluator agent — the manuscript's generic wording stays valid, but no
   Correct/Incorrect/Ambiguous taxonomy may be attributed to `yan2026crag`.
2. Per-claim support pass over the 24 remaining entries against local full texts
   in `papers/` (3 parallel slices). Result: **10 supported, 14 partly supported,
   0 unsupported, 0 not verified.**

Supported this round: `chan2025cag`, `cormack2009rrf`, `gao2023hyde`,
`asai2024selfrag`, `yan2026crag` (published), `snell2017proto`, `lang2024ood`,
`yao2023react`, `valmeekam2023planning`, `thakur2021beir`.

Partly supported — mandatory sentence-narrowing at Stage 4 revision (no claim is
false, each overstates its source in one clause):

| Key | Overstated clause | Narrowing |
|---|---|---|
| `lewis2020rag` | "price is a retrieval call every turn…" attributed to Lewis | Keep as author synthesis, or complete local full text (local copy is a 40-line summary) |
| `johnson2021faiss` | "common choice in local RAG pipelines" | Delete popularity clause; efficiency claim stands |
| `rebedea2023nemo` | "explicit refusal paths" | "Colang dialogue flows and topic restrictions" |
| `perez2022prompt` | "role-play attacks" attributed to Perez | Drop "role-play" here or cite separately |
| `jeong2024adaptiverag` | "autoregressive call" attributed to Jeong | "learned complexity classifier"; local copy is a 40-line summary |
| `liang2025reasoningrag` | "single-step vs multi-step" taxonomy | Source taxonomy is predefined vs agentic reasoning |
| `han2024wildguard` | "non-generative / avoid the generative call" | WildGuard is a fine-tuned 7B LM; separate from chat generator, not non-generative |
| `garcez2023neuro` | decomposition claim from 40-line local summary | Verify against primary text before submission |
| `es2024ragas` | "without replacing expert judgement" | Attribute only the no-expensive-annotation claim |
| `zhang2020bertscore` | whole-sentence cosine equated with BERTScore | BERTScore is token-level; claim is "same idea" only |
| `fan2024ragsurvey` | evaluation-heterogeneity / "collapsed into one score" | Triad (retrieval/generation/augmentation) supported; heterogeneity clause is not |
| `huang2026ragsurvey` | same joint sentence; "collapsed into one score" | Huang organises into 4 stages and treats aggregation as a special approach — weaken to multi-metric heterogeneity |
| `liu2023geval` | "aligned with human ratings… must be validated" as source claim | Source reports correlation (Spearman 0.514) + LLM-text bias; validation norm is author inference |
| `antico2024unimib` | "curriculum question-answering systems" | Source is broader institutional QA (exams, timetables, career) |

### Revised verdict

- **B3 closed as assessed**: claim support is now judged for all 34/34 entries;
  zero unsupported claims. Three verdicts (`lewis2020rag`, `jeong2024adaptiverag`,
  `garcez2023neuro`) rest on 40-line local summaries — flagged for primary-text
  completion, preferably at Stage 4.
- **B1 and B2 remain open** and are recorded Stage 4 revision items (bib upgrade to
  published versions where they exist; add `\ref{tab:embed-ablation}` in text).
- Failure Mode 1: evidence now sufficient to proceed (no hallucinated citations
  detected; 14 partly-supported wordings are the residual defect). Mode 6
  (methodology fabrication) remains INSUFFICIENT EVIDENCE because experiment code
  was not re-audited in this read-only stage.
- **Stage 2.5 verdict: PASS (conditional)** — proceed to Stage 3 REVIEW carrying
  B1, B2, the 14 narrowings, and Mode 6 as recorded revision items for Stage 4,
  to be cleared by the Stage 4.5 final integrity check. Recorded by author
  decision A (fix-round before review).
