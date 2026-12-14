# Verification Review Report — Stage 3′ (15 Dec 2026)

## Judge Record

- **Verification judge**: session model (single family; same family that drove revisions)
- **Round-1 panel provenance**: unavailable in Schema 6 carrier form (Round 1 ran as
  role-separated subagent panel with human-readable report) — all axes `unknown`, closed invalid form
- **Blind cross-model pass**: not_configured
- **Pre-committed criteria**: `paper/STAGE3P_PHASE1_CRITERIA.md`
  sha256 `1c69b817ce3dca24e9a64bf0bf15a117e43b0bd8232324115f9409539978d170`
- **Reviewer configuration**: `round1_cards_reused` (Phase 0 cards accepted by author, unchanged)
- **Routing**: card_mapped (slices by roadmap batch)
- **Apply-report chain**: not_run_no_reports — revision patch is git range `8d1521f..1d236d1`
- **Evidence seen**: roadmap + criteria (Phase 1); original/revised manuscripts at
  `8d1521f`/`1d236d1` + patch (Phase 2A, 3 blind slices); author Stage 4 report (Phase 2B only)
- **Contract deviation (recorded)**: Round-1 artifacts are not Schema 7/6/11 machine
  form, so input-manifest and `check_re_review_synthesis.py` gates cannot execute.
  The three-gate substance was followed; no silent fallback.

This verification round ran on the same model family that drove the revisions;
over-optimization to this judge's latent biases is possible (Ren et al. 2026,
arXiv:2607.13104 §8.1.2).

## Decision: Major Revision → Stage 4′ (single re-revise)

Derivation: must_fix PARTIALLY_ADDRESSED items MF1, MF4, MF5, MF6, MF7 carry
residuals classified `must_fix` (rule B4) → Major. No must_fix is
NOT_ADDRESSED/MADE_WORSE/CANNOT_VERIFY (B3 does not fire); should_fix addressed
rate 5/5 (FULLY or PARTIALLY). No silent verdict changes at Phase 2B: all Phase 2A
verdicts stand; author claims that disagreed with evidence are recorded below
without adjustment.

## must_fix checklist

| Item | Verdict | Anchor (revised) | Residual gap (→ Stage 4′) |
|---|---|---|---|
| MF1 In-sample qualification | PARTIALLY_ADDRESSED | `main.tex:46`, `06-conclusion.tex:10` vs unqualified headline `:4` | Abstract lacks explicit "only fallback thresholds holdout-validated / gate anchors not"; Conclusion headline paragraph unqualified |
| MF2 IPS planner | FULLY_ADDRESSED | `academic_tools.py:269-325`, callers `react_agent.py:261,458-464`, `server.py:770`; 12 tests pass (re-run in 2A) | — (sem 1–2 packet exemption defined) |
| MF3 Multi-turn profiled | FULLY_ADDRESSED | `04-result.tex:332-353`; traces recomputed exactly (PI 0/20, HW 0/20, AM 15/20) | claim rests on planner tests for load, previews truncated (N2) |
| MF4 Cost per stratum | PARTIALLY_ADDRESSED | `main.tex:46`; `04-result.tex:310` | Abstract "safety cost measured per workload stratum" overclaims: safety cost is per-1,000 aggregate only; no $ per correct answer / per stratum |
| MF5 Statistics | PARTIALLY_ADDRESSED | `04-result.tex:41-59,82,293-308` | Hit@3 and per-programme CIs absent; `tab:routing` FRR rows still pool denominators in presentation |
| MF6 18 narrowings | PARTIALLY_ADDRESSED | 13/18 clauses FULLY (anchors in slice report); Garcez `02:35`, Es `05:30`, Liu `05:30` NOT_ADDRESSED at `1d236d1`; Fan/Huang + universals PARTIALLY | 3 clauses untouched at commit (Es/Liu edits exist in working tree but were excluded from the selective commit as same-line hunks shared with a parallel session); Garcez never edited |
| MF7 Bib B1 + refs B2 | PARTIALLY_ADDRESSED | `refs.bib`@1d236d1: 7/34 preprint-only (20.6%), no fabricated DOIs; `tab:embed-ablation` now referenced `04:133` | New table `tab:multiturn` (`04:339`) never `\ref`-ed — B2 regressed on a new table |

## should_fix checklist

| Item | Verdict | Notes |
|---|---|---|
| SF1 Positioning + Jev framing | PARTIALLY_ADDRESSED | Table exists (advising systems merged into one generic row); Methods still calls Jev "non-autoregressive" / "does not use a generative LLM" (`03:42,94`) contradicting black-box framing |
| SF2 Hosted config + costs | PARTIALLY_ADDRESSED | Provider/snapshot/temperature/repetitions incomplete in committed text (some additions exist only as uncommitted parallel-session hunks) |
| SF3 RQ closure + implications | PARTIALLY_ADDRESSED | RQ1–RQ4 answered (`06:10`); policy/adoption audience absent |
| SF4 Stakeholder limits | PARTIALLY_ADDRESSED | At commit: language non-stratification and profile governance absent (sentences exist in working tree, uncommitted); fallback safety only in Methods |
| SF5 Mode 6 recording | FULLY_ADDRESSED | Via recorded INSUFFICIENT with rationale (criterion allowed this path); no new code audit performed |

## consider items

Keyword academic advising FULLY (`main.tex:49`); faculty name FULLY (consistent);
IPS gloss FULLY (`03:96`); non-autoregressive definition PARTIALLY (ostensive only, `03:42`).

## New issues (frozen at Phase 2A)

| # | Attribution | Severity | Location | Description |
|---|---|---|---|---|
| NEW-1 | regression | minor | `academic_tools.py:317-321` | Unparseable IPS fails open to the 24-credit cap silently (`ips_cap=None`) — a new failure mode introduced by the fix itself |
| NEW-2 | indeterminate | minor | exp-053 traces | Answer previews truncated (~200 chars); "no 24-credit load issued" cannot be verified from traces alone, only from planner tests |
| NEW-3 | regression | minor | `04-result.tex:339` | `tab:multiturn` orphan (counted in MF7) |
| NEW-4 | regression | minor | `02-related-works.tex:6` | FAISS narrowing produced tautological wording |
| NEW-5 | previously_missed | minor | `04-result.tex:41` | Programme abbreviations (TSD/TRKB/TE/RN/TI) undefined and denominators not reconcilable with corpus distribution text |

## Phase 2B claim matching (author Stage 4 report vs 2A evidence)

- "18 narrowings" claim: **inaccurate at commit** — 13/18 clauses landed in
  `1d236d1`; Es/Liu edits were lost to same-line selective-commit interleaving
  with a parallel session (present in working tree). No verdict adjustment:
  2A verdicts stand, residual carried to Stage 4′.
- "B1 resolved": accurate for preprint ratio (20.6%); optimism offset by NEW-3.
- "SF4 stakeholder sentences added": present in working tree, absent at commit —
  recorded as PARTIALLY per committed artifact.

## Residual scope for Stage 4′ (one re-revise, then 4.5)

1. Abstract: add explicit only-fallback-holdout qualification; fix MF4 wording
   ("latency/token cost measured per stratum", drop safety-per-stratum claim).
2. Conclusion first headline paragraph: add development-corpus qualifier.
3. Add `\ref{tab:multiturn}` sentence; define programme abbreviations at first
   use in the per-programme sentence.
4. Garcez narrowing; commit the working-tree Es/Liu narrowings; finish
   Fan/Huang triad scope and remaining universals (Intro L7 tail, L9).
5. Methods: replace internal Jev characterisations with black-box wording.
6. NEW-1: fail closed or surface `ips_cap=None` explicitly in summary/notes
   when IPS is supplied but unparseable, with a test.
7. Hit@3 CI + `tab:routing` denominator note (MF5 remainder).
8. Ensure SF4 sentences (language, governance) land in the committed tree.
