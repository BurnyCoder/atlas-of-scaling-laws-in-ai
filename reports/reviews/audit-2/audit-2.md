# Audit 2: independent scientific audit of the atlas

**Author:** Libor "Burny" Burian (audit carried out by Claude Code) · **Date:** 2026-11-28 · **Protocol:** [protocol.md](protocol.md), committed before any finding · **Agent brief:** [agent-brief.md](agent-brief.md) · **Findings:** `findings-*.json` in this folder · **Census:** [results/audit2_review.json](../../../results/audit2_review.json)

## Summary
This audit checked whether the atlas's results are scientifically sound, whether its hypotheses are evaluated correctly, whether methods and field definitions are used correctly, and whether every claim in every file is factually correct and sourced. It did not read earlier reviews.

**Verdict.** The curated numbers held up; the analyses and the descriptions of them needed correction.
- **Numbers.** No constant value was wrong. Most errors were in words: setup fields, fitted ranges, attributions, and prose that overclaimed.
- **Analyses.** Three analyses had substantive problems, and all three are fixed:
  - A1's window comparison used a statistical test that could not reject, and its conclusion was reversed.
  - A2's post hoc frontier check did not follow Epoch's selection procedure, and its verdict flipped.
  - A3 did not apply the protocol's rounding rule, so one reported mismatch was spurious and one explanation was wrong.
- **Verification.** The atlas described verification more strongly than the method supports. A negative control quantifies the gap.

<!-- BEGIN atlas:audit2-rate -->
| Audit 2 (census of all sources) | Count | Share |
|---|---|---|
| Sources with at least one critical or major finding in their data file | 14/135 | 10% |
| Sources with at least one finding of any severity | 75/135 | 56% |
| Critical value or meaning errors in items that had a passing verification verdict | 0 |  |

All 257 findings by severity: critical 2, major 38, minor 180, nit 37. By status: fixed 233, no-change-needed 16, not-fixed 8. A census by an AI auditor, so a lower bound on the true number of errors (protocol: reports/reviews/audit-2/protocol.md).
<!-- END atlas:audit2-rate -->

## How the audit was done
1. **Pre-registration.** Scope, severity rubric, finding schema and outcome measure were committed in [protocol.md](protocol.md) before any finding.
2. **Parallel re-check.** Ten AI agents worked on disjoint files, following [agent-brief.md](agent-brief.md):
   - eight checked the source YAMLs of one chapter each;
   - one checked the literature and state-of-the-art reviews and the bibliography;
   - one checked the site text, functional forms, overview notes and docs.

   Each agent read the exact cached text the verifier uses, used the web where the cache was insufficient, and recorded every edit with its evidence.
3. **Methods and statistics.** The lead auditor re-derived each analysis from the code and the source texts, and fixed the problems below with tests written first.
4. **Checking the checkers.**
   - Every quoted evidence excerpt in the findings was matched automatically against the cached source text, after splitting at elisions. The few fragments that did not match quote other documents (another source, another arXiv version, METR's code, the AI Index PDF) or LaTeX that renders differently; those were confirmed by direct search.
   - A seeded random fifth of the fixed data findings was re-read against its evidence by the lead auditor; no incorrect fix was found.
5. **Integration.**
   - Every open decision was resolved and recorded in the findings files (`resolution`).
   - All sources were re-verified, which raised no failures and no metadata problems.
   - All results and report blocks were regenerated.

## Hypothesis verdicts
| Analysis | Pre-registered criterion | Verdict before the audit | Verdict after the audit |
|---|---|---|---|
| A1, main fit | Refit outside METR's stored 95% interval counts as a failure | Reproduced (computational) | Unchanged and correctly evaluated. The criterion has little power, and the refit is the same computation on METR's own estimates. |
| A1, window difference (post hoc) | none | "Not statistically distinguishable" | **Withdrawn.** The paired bootstrap is degenerate (generated note below). Chow's predictive-failure test rejects consistency of the 2023 models with the 2024-onward line, driven by GPT-4 (March 2023). |
| A2, notable models | Refit outside Epoch's published 90% interval counts as a failure | Reproduced | Unchanged and correctly evaluated, with low power. |
| A2, frontier (post hoc) | none | Reproduced | **Fragile.** Following Epoch's notebook (A2e), it is not reproduced: the point is just below the interval, though the intervals overlap. Ranked from 2010 only (A2d), it is reproduced. |
| A3 | Any check disagreeing beyond the source's rounding counts | Tolerances chosen by the curator | **Rounding intervals implemented.** See the A3 changes below. |
| A4 | Descriptive | Panels pooled several quantities | **Split by quantity**, with perplexity fits on their own panel (D14). |
| R1 | Replacement for the per-batch spot-check | Rate from a "random" sample | The sample's ids were reconstructed afterwards, so its randomness is unverifiable. It is now labelled as such, and this census reported next to it. |

<!-- BEGIN atlas:a1-window -->
Post hoc. A1a (from 2023) minus A1c (from 2024) doubling time, days: 26.5 days.
- **Paired bootstrap (superseded, degenerate):** 95% CI 0.0 to 48.9. Only 2 of the 14 models are in the 2023-onward window alone, so 10.9% of resamples contain none of them and give a difference of exactly zero. Because that share exceeds the 2.5% tail, the lower end is zero by construction: this interval cannot test whether the windows differ.
- **Chow predictive-failure test** of the 2 models released in 2023 against the 2024-onward line: F(2, 10) = 18.2, p = 0.00046; it rejects consistency at the 5% level. Residuals from the back-extrapolated 2024-onward line, in doublings: gpt_4 +2.96, gpt_4_1106_inspect +0.71. In units of prediction error plus METR's own measurement error (z): gpt_4 4.1, gpt_4_1106_inspect 1.0. The test assumes normal, equal-variance residuals and, with two early models, cannot tell a change of slope from one atypical model.
<!-- END atlas:a1-window -->

<!-- BEGIN atlas:a2-frontier -->
- Post hoc: A2e (running top ten among all earlier models, 2010 to the blog date) vs Epoch's published frontier estimate: ×4.84/year (90% CI 4.59–5.10) vs published ×5.3 (4.9–5.7): **not reproduced** (the intervals overlap).
- Post hoc: A2d (running top ten among models from 2010 on, to the blog date) vs Epoch's published frontier estimate: ×5.02/year (90% CI 4.73–5.30) vs published ×5.3 (4.9–5.7): **reproduced** (the intervals overlap).
<!-- END atlas:a2-frontier -->

## Methodological findings
Ordered by severity. Each has an entry in [findings-lead.json](findings-lead.json) or the batch file named.

1. **A degenerate test (critical, lead-01).**
   - **Problem.** The 2023-onward and 2024-onward windows are nested and differ by two models. A resample that draws neither makes both fits identical, and such resamples exceed the 2.5% tail, so the interval's lower end is zero whatever the data say. "The interval includes zero" was a property of the design, not evidence of no difference.
   - **Fix.** Chow's predictive-failure test ([Chow 1960](https://doi.org/10.2307/1910133)) is used instead, with per-model z-scores that add METR's own measurement error (deviation D9).
2. **The frontier selection did not follow the source (major, lead-02 and macro-02).**
   - **Problem.** Epoch defines frontier models as those "in the top 10 of training compute when they were released". Its notebook ranks over all years, pools same-date models and drops two AlphaGo outliers. A2d ranked only models from 2010 on.
   - **Fix.** A2e implements the notebook (D10). The CSV's own frontier flag marks the running top five, not the top ten, and is labelled so.
3. **The protocol's rounding rule was not applied (major, lead-03 and lead-04).** All A3 checks now compare rounding intervals (D11). This changed three conclusions:
   - Chinchilla's Table 3 row is not a mismatch within rounding, and at the paper's own FLOP count it lies inside the range.
   - Llama 3's mismatch survives even the most favourable rounding, so the written explanation ("probably rounded too coarsely") was wrong.
   - Besiroglu et al.'s "approximately 70" tokens per parameter is consistent with the rounded constants, but cannot be tied to a budget (lead-05).
4. **Readings reported one-sidedly (major, lead-06 and modalities-01).** The perplexity reading of Aghajanyan et al.'s constants makes the code fit's floor a perplexity below one, which is impossible. "Impossible" was also used where "implausible" is correct. The text now reports both implications.
5. **Verification described too strongly (major, lead-08 and lead-12).**
   - **Problem.** "Every quote and constant is machine-checked" and a single passing count included hand-checked and weak items. "Found" only means written somewhere in the text.
   - **New control.** Each found constant was shifted by one unit in its last digit (table below): the verifier often still finds the shifted value.
   - **Verifier bug (p2-25).** A common number with a manual note kept "found" even when its context check failed.
   - **Fix.** Counts are now split, the wording corrected, the bug fixed and every source re-verified.

   <!-- BEGIN atlas:verification-control -->
| Constants | Perturbed values also found | Share | Items with at least one perturbed value found |
|---|---|---|---|
| All constants found by the matcher | 742 / 2326 | 32% | 41% |
| Common numbers (small whole numbers, short decimals) | 551 / 1000 | 55% | 67% |
| Other numbers | 191 / 1326 | 14% | 22% |

Post hoc (audit 2): each constant with a found or weak verdict was shifted by one unit in its last stored digit, both ways, and the same matcher was run on the same cached text. The share estimates how often a one-digit transcription error would still pass verification.
<!-- END atlas:verification-control -->
6. **Sampling and flow presented as more than they are (major, lead-10 and lead-11).**
   - Review 1's sample was called random, but its ids were reconstructed afterwards.
   - The PRISMA-style flow starts from a candidate list that the survey agents had already screened, with no logged queries.
   - Both are now stated as limitations.
7. **Smaller issues (lead-07, lead-09, lead-13, lead-14):**
   - inconsistent counts of new findings across documents;
   - hand-typed source numbers in the report generator and tests;
   - an overclaim in the summary;
   - A1's SOTA flag not recomputed inside each window, as METR's code does.

## Findings in the data and prose
- **Data files.**
  - The sources with critical or major findings are listed in [results/audit2_review.json](../../../results/audit2_review.json).
  - Typical problems: a FLOP convention misstated (Chinchilla Approaches 1 and 2; Busbridge et al.), an evaluation set or metric misdescribed (Ye et al.; Krajewski et al.; Liang et al.), a fitted range wider than the paper's models (Cuervo et al.), out-of-sample models presented as the fit range (Ghorbani et al.), a benchmark misattributed (Li et al. 2026), a caveat contradicted by the source's charts (OpenAI GPT-5), and prose that inverted a result (Sorscher et al.; Cheng et al.).
  - All were fixed with evidence ([findings files](.)).
- **Reviews and bibliography.**
  - The literature review listed learning-rate decay among Porian et al.'s causes of the Kaplan–Chinchilla gap. Porian et al. find it is not essential (critical, P1-01, fixed).
  - Other fixes corrected attributions (Pearce & Song vs Porian et al.), "faster for frontier models" (Epoch finds similar growth), and "error amplification grows with team size" (Kim et al.: only coordination overhead does).
  - The bibliography had no metadata errors.
- **Site, forms and docs.**
  - No functional form was wrong.
  - The verification badges counted weak and manual items as found, and the exponent atlas pooled different quantities in one panel. Both are fixed.
- **Candidate list.** Metadata errors (titles, first authors, organisations, dates) were corrected to match the verified source files. Notes that recorded the survey's view were annotated "[audit 2: …]" rather than overwritten, so the survey record is preserved.

## Not fixed
Recorded with reasons in the findings files (`status: not-fixed`):
- **New extractions** (EFF-21, testtime-04) are outside an audit that corrects rather than adds. Both are on the README to-do list.
- **Optional bibliography and label preferences** (P1-25, P1-26, P1-27): none is cited in the paper.
- **Busbridge et al.'s quote** drops a condition that the fifteen-word limit leaves no room for; the explanation states it.

## Limitations of this audit
- **AI auditor.** The auditor is an AI system. The census is a lower bound: agents miss errors, and they may share blind spots with the agents that curated the data.
- **Spot-check scope.** The lead auditor re-read a sample of the agents' fixes, not all of them. The automatic evidence check confirms that quotes exist, not that they were interpreted correctly.
- **No human expert** has reviewed the featured entries.
- **Post hoc changes.** All analysis changes were made after seeing the original results. They are labelled post hoc (D9–D14), and each change is justified by the source's own procedure or the protocol's own rule, not by its outcome. The A2 frontier verdict, for example, became less favourable.

## Reviewer-style assessment
- **Soundness:** good for the curated data. The analyses were fair before the audit and good after it.
- **Main remaining weakness:** a "found" verdict is weak evidence of exact digits, so the atlas's accuracy rests on reviews of meaning, which have been done by AI only.
- **Requests:** a human expert review of the featured entries; locator-level matching of constants (README to-do M8); logging of search and screening for future additions.
