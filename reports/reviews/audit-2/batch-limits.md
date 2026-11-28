# Audit 2, batch `limits`: re-check report

**Date:** 2026-11-28 · **Auditor:** Claude Code re-check agent, following [protocol.md](protocol.md) and [agent-brief.md](agent-brief.md) · **Findings:** [findings-limits.json](findings-limits.json)

## Sources checked (16 of 16)
caballero2022, cemri2025mast, gao2022overopt, gao2024sae, gema2025inverse, li2025misfitting, lourie2025, nguyen2026horizons, ord2025logx, ord2025rlineff, ord2025rlscale, schaeffer2023, sengupta2025upscale, sorscher2022, villalobos2023, wei2022.

**Method.**
- I dumped the normalized cached text that the verifier uses (same cache key and `atlas.textnorm.normalize`) for every source. I read the three Ord essays and the Epoch review in full, and read the relevant sections of each paper.
- For every constant, point, quote, metadata field (checked against the cached arXiv metadata), form, setup field, prose field, caveat citation and `candidates.csv` row, I searched for the value and its context.
- Cross-checks:
  - Recounted sengupta2025upscale's Table 11 (45 rows; 22 links, 29 without training code, 27 without analysis code).
  - Recomputed MAST's 1,642 traces from its Table 1.
  - Checked the BoN KL values (log n − (n−1)/n).
  - Checked the SAE log base against the paper's other exponents.
  - Recomputed the o1 chart spans from `digitize/openai2024o1/compute.yaml`.
- After editing, all eight edited files pass `load_selected`. `atlas verify --no-save` on them reports 0 failing items.

## Findings by severity
| Severity | Count | Fixed | Needs decision | No change |
|---|---|---|---|---|
| critical | 0 | 0 | 0 | 0 |
| major | 1 | 1 | 0 | 0 |
| minor | 15 | 10 | 5 | 0 |
| nit | 2 | 0 | 1 | 1 |

Source data files with at least one critical or major finding: **1 of 16** (sorscher2022).

## Each finding in one line
- **limits-01 (major, fixed):** sorscher2022 expert said a perfect metric turns the power law into an exponential. The paper says a fixed fraction kept gives no asymptotic advantage; exponential scaling needs the Pareto frontier, pruning harder as initial data grows. Expert and layman text rewritten.
- **limits-02 (minor, fixed):** sorscher2022 "without loss of accuracy". Table 1 gives top-5 of 90.466% vs 90.848% unpruned, within the 0.54-point two-SD seed spread. Summary, expert text and a stat note now say "close to full-data accuracy".
- **limits-03 (minor, fixed):** wei2022 kept 13 of the 22 numeric Table 1 rows, with no screening record. Added the nine missing rows (values checked).
- **limits-04 (minor, fixed):** wei2022 note said "each row comes from a different model family and paper"; GPT-3 and Gopher each have several rows. Reworded.
- **limits-05 (minor, fixed):** cemri2025mast's +9.4 is in percentage points (25.0 → 34.4 on 32 ProgramDev-v0 tasks) and came from refined role prompts, not a workflow change. Note corrected; value unchanged.
- **limits-06 (minor, fixed):** caballero2022 said "well past/beyond the break"; the paper gives 720 against a break at about 415. Reworded.
- **limits-07 (minor, fixed):** ord2025logx said the charts "cannot distinguish" o1 from brute force; Ord says it is "hard to distinguish". Also added his human-performance baseline and his slope-or-plateau criterion.
- **limits-08 (minor, fixed):** ord2025rlineff law name said "information learned"; Ord's figures are upper bounds on the information available. Renamed.
- **limits-09 (minor, fixed):** ord2025rlineff omitted Ord's own hedges (ceilings may not be reached; partial-credit rewards can carry more than one bit). Added a caveat and made the pretraining bit bound precise.
- **limits-10 (minor, fixed):** ord2025rlscale said "about" two orders of magnitude and called the span "assumed". Ord says "almost exactly", as his reading of the axes. Summary, note and caveat updated.
- **limits-11 (minor, fixed):** gao2024sae eval_set "a late layer" changed to "a layer five-sixths of the way in, mean-subtracted and unit-normalized" (Sec. 2.1).
- **limits-12 (minor, needs-decision):** README line 68 says the slope ratio "does not depend on" the span reading. With the digitized points it is 0.569 under the tick reading and 0.658 under an equal-span reading, because the panels span different ranges (1.88 vs 1.63 decades). Rewording proposed.
- **limits-13 (nit, no change):** README's attribution of a "about 100× per panel" reading to Ord is supported (see below).
- **limits-14 (minor, needs-decision):** candidates.csv gives nguyen2026horizons' org as Stanford; the paper says UC Berkeley.
- **limits-15 (minor, needs-decision):** candidates.csv note for wei2022 says "figures"; the data are in Table 1.
- **limits-16 (minor, needs-decision):** candidates.csv note for ord2025logx says "unlabeled log-x charts"; the critique is of log-x charts in general.
- **limits-17 (nit, needs-decision):** candidates.csv row for lourie2025 is marked `verified` but its note says "(search only)".
- **limits-18 (minor, needs-decision):** overview.yaml title "the scale at which tasks are solved". Emergence in Wei et al. means above-chance performance. Retitle proposed.

## What Toby Ord says about the o1 chart's span (for the README)
- Ord writes that, although the numbers were removed, both panels are "on a logarithmic x-axis covering almost exactly two orders of magnitude of scaling (100x)".
- He applies that 100x as the compute change between the first and last points of each panel:
  - test-time: from roughly 20% to 80%;
  - RL: from about 33% to 66%.
- From this he infers a 10,000x RL scale-up to match the test-time gain.
- The README's attribution is therefore correct.
- Nuance from the atlas digitization (an atlas inference that assumes base-ten minor ticks):
  - the training axis itself spans about two decades, so Ord's reading of that axis roughly matches the ticks;
  - the plotted points span about 1.88 decades (≈76x) in the training panel and 1.63 decades (≈43x) in the test-time panel;
  - so the overstatement comes from treating the axis span as the points' span.

## Lead actions required
- **Refresh wei2022's verdicts.** Its point indices shifted, so its saved verdicts in `results/verification.json` are stale. Run `uv run atlas verify --source wei2022` (saving) before CI. No other edit in this batch changed a value, point or quote, so no other verdict hash changed.
- **Decide limits-12 and limits-14 to limits-18.** They concern shared files (README.md, data/candidates.csv, data/overview.yaml).

## What I could not check, and why
- **Figure-only content:**
  - gao2022overopt's α and β coefficients (Fig. 3);
  - caballero2022's per-task fits;
  - gao2024sae's plot range for n (Fig. 1b).
- **SAE log base.** The paper never states it. Natural log gives an effective n-exponent of about −0.16 at k = 32, consistent with the paper's ≈ −0.26 for GPT-2 small and its statement that larger subject models have worse exponents. Base 10 would give about −0.035, close to the paper's −0.04 for pure Gaussian noise. So the natural-log assumption is well supported, but it remains an assumption.
- **Ord essays.** I could not view the chart images; I checked only Ord's text.

## Checked and found correct (no edits)
- gao2022overopt: BoN and RL forms in d = √KL for gold reward, R(0) = 0, the 1,000/60,000 validation, KL penalty acting like early stopping.
- gema2025inverse: Table 1 criteria (2% accuracy or 0.05 RMSE, non-overlapping CIs), repetitions, caveats.
- li2025misfitting: all eight Table 1 counts, abstract quotes, replication claims.
- lourie2025: 46 tasks, 18 of them predictable (39%), the three-factor reversal.
- nguyen2026horizons: 228 tasks, 26 AIs, 79 families, the 2–30 min flat region. Models beat the baseline only in point estimate; the exponential trend is not challenged.
- schaeffer2023: 5 of 39, 4 preferred, >92%. The dispute against wei2022 is supported (their reference [33] is Wei et al.), and the authors' "not claiming LLMs cannot display emergence" is captured.
- sengupta2025upscale: 45/22/29/27 and 48.9/64.4/60%, consistent with its own Table 11. One row there is labelled "Hoffmann et al. (2022)" twice where Table 10 has Tay et al. (2022); the counts are unaffected.
- villalobos2023: date, license, quotes, M4/BNSL takeaway.
- Metadata (title, first author, v1 date, version, license) matches the cached arXiv metadata for all 12 arXiv sources. The Ord and Epoch page dates match the pages.
- gao2024sae Eq. 3: all six constants and their signs, the form `sae_joint_latents_sparsity` in `data/forms.d/rllimits.yaml`, convergence (not compute-optimal), normalized MSE. No form problems found.
