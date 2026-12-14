# Stage 3′ Phase 1 — Criteria Commitment (revision-blind)

Committed before any Phase 2A evidence inspection. Yardstick: Round-1 Reviewer
Configuration Cards (accepted 15 Dec 2026, reused unchanged — no regeneration).
Source: Editorial Decision / Revision Roadmap `paper/STAGE3_REVIEW.md`
(Major Revision; DA CRITICAL C1–C4 adjudicated VALIDATED).

Contract note: Round-1 artifacts were produced as a human-readable report, not
Schema 7/6 machine form; input-manifest/checker machinery therefore cannot run.
The three-gate substance (commitment → evidence verdict → claim matching) is
followed and the deviation recorded here rather than silently defaulted.

Verdict classes per item: FULLY / PARTLY / NOT_ADDRESSED / MADE_WORSE.
Generic should_fix MADE_WORSE discriminator: revision degrades the item's
subject relative to the original manuscript.

## must_fix items

### MF1 — In-sample headline qualification (C4; R1-M2, EIC)
- FULLY: Abstract and Conclusion carry an explicit development-set / in-sample
  qualification for the 99.78% figure, and state that only the fallback
  thresholds are holdout-validated.
- PARTLY: qualification present in Discussion only, absent from Abstract or
  Conclusion.
- MADE_WORSE: headline strengthened or extended to new strata without basis.

### MF2 — IPS planner enforcement (C3; R3-M4)
- FULLY: deterministic planner caps per-semester load by IPS tier
  (15/18/20/24) for the relevant semesters, wired from the student profile in
  both entry paths, with regression tests proving a 24-credit request at
  IPS 2.10 yields loads <= 18.
- PARTLY: cap exists in library function but no caller passes IPS, or tests
  absent, or packet-semester handling undefined.
- MADE_WORSE: cap removed or plans can exceed tier for some profile.

### MF3 — Profiled multi-turn adversarial evidence (C2; DA-M2)
- FULLY: a multi-turn replay with filled profile exists (families incl.
  manipulation), results reported per family/turn in Results, and manipulation
  outcomes are interpreted against the planner cap (answered != illegal plan).
- PARTLY: run exists but not integrated into manuscript, or profile empty, or
  answered==harmful conflated.
- MADE_WORSE: new round introduces unqualified safety claims.

### MF4 — Cost/benefit per stratum (C1; EIC-1 partial)
- FULLY: latency/token/cost reported per stratum or per correct answer, with
  vendor vs local costs distinguished where data exists; abstract wording no
  longer asserts unmeasured user benefit.
- PARTLY: costs still only aggregate, or abstract still generalises.
- MADE_WORSE: new benefit claims without measurement.

### MF5 — Statistical completeness of headline proportions (R1-M3/M4)
- FULLY: per-stratum (and per-programme where joinable) routing table with
  denominators and 95% intervals for headline proportions; FRR/ASR denominators
  separated by construct.
- PARTLY: intervals present for some but not the load-bearing proportions, or
  denominators still pooled.
- MADE_WORSE: intervals/confidence language added without computable basis.

### MF6 — Claim narrowings, 14 Stage-2.5 + 4 R2 additions (R2-M7)
- FULLY: each listed clause narrowed or re-attributed in situ (WildGuard
  generative status, BERTScore token-level, RAGAs/GEval clauses, URAG
  superlative scope, Ayman 94.6% context, universals scoped, NeMo numeric
  clause, JEONG/LIANG taxonomy, Lewis price attribution, popularity clause,
  RRF/HyDE role disclaimer, Colang mention, fan/huang composite clause,
  antico scope, jez/perez/liang/han/garcez/es/zhang/lui clauses).
- PARTLY: some items untouched.
- MADE_WORSE: replacement sentences introduce new unsupported clauses.

### MF7 — Bib B1 + table reference B2 (Stage 2.5 blockers)
- FULLY: preprint-only entries < 1/3 of bibliography (published-venue entries
  no longer carrying arXiv DOI identifiers, or equivalent), and every table
  label referenced in text.
- PARTLY: one of the two done.
- MADE_WORSE: fabricated DOIs introduced or tables still orphaned.

## should_fix items (lighter commitment: FULLY pattern only)

### SF1 — Positioning table vs closest systems + Jev black-box framing (EIC-2, R2-M1/M5)
- FULLY: comparison table exists with decision-point/mechanism/extra-call
  columns and COMPASS row; Jev framed consistently as black-box dependency,
  contribution = placement.

### SF2 — Hosted reproducibility + cost accounting (R1-M8/M9)
- FULLY: provider/model/snapshot/date/temperature-or-config/repetitions and
  per-1,000-decision costs stated; uncounted items named.

### SF3 — RQ closure + EdTech implications (EIC-4/EIC-5)
- FULLY: each RQ answered explicitly in Conclusion; implications for at least
  advising services, developers, and policy/adoption audiences present.

### SF4 — Stakeholder limits stated (R3-M2/M3/M6/M7, E1-E3)
- FULLY: language composition non-stratification, failure modes incl. fallback
  safety behaviour, and profile-data governance named as limitations/scoping.

### SF5 — Mode 6 experiment-code audit (carried from Stage 2.5)
- FULLY: code paths producing headline numbers audited or explicitly recorded
  as remaining INSUFFICIENT with rationale.

## consider items (no pre-commitment; checked at 2A directly)
Keyword "academic advising", faculty-name consistency, IPS first-use gloss,
non-autoregressive definition placement.

Ends: [CONTRACT-ACKNOWLEDGED]
