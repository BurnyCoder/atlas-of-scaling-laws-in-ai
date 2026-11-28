# Review and analysis protocol (pre-registration)

**Author:** Libor "Burny" Burian · **Date:** 2026-11-28 · **Status:** committed before any source extraction, quote verification or refit.

This atlas is a structured literature review, not a training study. The protocol follows the spirit of [PRISMA 2020](https://www.prisma-statement.org/) for systematic reviews: it fixes the inclusion rules, extraction procedure, verification thresholds and the few quantitative analyses before any data is extracted, so the results cannot steer the method.

## 1. Question
What scaling relationships between resources (parameters, data, training compute, test-time compute, RL compute, number of agents, time) and capability metrics have been reported for AI systems? For each one, what exactly was reported (functional form, constants, fit range, setup), and how strong is the evidence?

## 2. Search and candidate set
- **Seed search (2026-11-28):** three independent web surveys of arXiv, lab blogs, model-release posts, Epoch AI, METR and existing aggregators ([Epoch's 2023 review](https://epoch.ai/blog/scaling-laws-literature-review), [Awesome-ScalingLaws](https://github.com/RZFan525/Awesome-ScalingLaws), [(Mis)Fitting survey](https://arxiv.org/abs/2502.18969)).
- **Candidate list:** [`data/candidates.csv`](../data/candidates.csv), 135 rows at the time of writing. Each row records a proposed category, a tier and whether the survey opened the page (`verified`) or saw only a search snippet (`unverified`).
- Later additions are appended with their date, so the flow from candidates to included sources stays auditable.

## 3. Inclusion and exclusion
**Include** a source if it reports, for an AI system, a quantitative relationship between a scaled resource and a metric. That can be:
- a fitted law (`claim_strength: law`);
- a measured trend over several points (`trend`);
- or a quantitative observation about scaling (`observation`, e.g. "multi-agent beat single-agent by X%").

**Featured tier:** published constants, tabulated points, a released dataset, or a figure that can be digitized with labelled axes.

**Exclude:**
- sources whose page cannot be retrieved by any route in §5;
- claims that exist only in a livestream, or in a social-media post with no archived copy;
- secondary reporting when the primary source is available (cite the primary source instead);
- CC BY-ND material, which is linked but not redrawn.

## 4. Extraction protocol
For each included source, one YAML file in `data/sources/` records the following.
- **Metadata:**
  - title, authors, organization and date;
  - URL, with arXiv id and pinned version;
  - license (read from the arXiv abs page or the site, never typed by hand);
  - category, tier and claim strength;
  - a `vendor_reported` flag for claims made by the vendor about its own product.
- **Per law:**
  - axes with units;
  - setup: metric and unit, eval set, parameter definition (non-embedding, total or active), compute unit and FLOP convention, and whether the law gives reducible or total loss;
  - functional form, as a key into `data/forms.yaml`;
  - each constant with a locator (equation, table, figure, section), plus SE or CI if reported;
  - fit method and fit range.
- **Points:** each point carries a provenance level:
  - `equation`;
  - `table`;
  - `text`;
  - `dataset`;
  - `digitized`: read from a figure with a calibration file;
  - `schematic`: axes unlabelled in the source; plotted on normalized axes only.
- **Quotes:** at most 1 quote of ≤15 words for sources that are not openly licensed; up to 3 quotes of ≤40 words each for CC BY or CC0 sources. Each quote has a locator.
- **Caveats and disputes:** each one cites a source id.

**Prose rule:** explanatory prose may not contain raw numbers. Numbers enter prose only through templates that resolve to stored, located constants.

## 5. Verification thresholds (decided now)
- **Retrieval order:**
  1. httpx;
  2. Playwright with the installed Chrome;
  3. Wayback raw snapshot;
  4. documented manual check with an evidence URL.

  An HTTP 403/429 means "blocked", not "dead".
- **Quote verdicts:**
  - *Verbatim:* the normalized quote is an exact substring of the normalized source text.
  - *Near-verbatim:* every digit token matches exactly, and rapidfuzz `partial_ratio` ≥ 95.
  - *Fail:* anything else. A quote that fails is fixed or removed, never kept.
- **Constants:** each value must appear as a number token in the source text, with mantissa and exponent compared separately. If the value lives only inside an equation image or a figure, it is marked for manual review with the reason recorded.
- **Internal consistency:** wherever a source states a derived quantity (e.g. an allocation exponent or a predicted model size), the extracted constants must reproduce it within the rounding of the source. A mismatch is reported in the entry, not silently fixed.
- **Independent spot-check:** after each category batch, a separate reviewer agent re-checks a random 25% of that batch's entries against the sources. Every error found triggers a full re-check of that batch.

## 6. Quantitative analyses (CPU only)
| ID | Question | Data | Method | Counts as a failed reproduction if |
|---|---|---|---|---|
| A1 | Can METR's time-horizon doubling time be reproduced from its released data, and how sensitive is it to analysis choices? | METR `benchmark_results_1_1.yaml` (CC BY 4.0), sha256 and fetch date recorded | OLS of log2(p50 horizon) on release date, with METR's filters (SOTA points; central estimate ≤ 16 h); bootstrap over models (10,000 resamples) for 95% CIs. Sensitivity: fit start year (2019, 2023, 2024), frontier filter on/off, release vs. evaluation date. | the point estimate lies outside the 95% CI stored in the same file, for the same window. Because METR bootstraps hierarchically over tasks and runs while we bootstrap over models, a mismatch is reported as a method difference, not as an error by METR. |
| A2 | Can Epoch's 4.1×/yr growth in training compute of notable models be reproduced from its released CSV? | Epoch `notable_ai_models.csv` (CC BY 4.0), dataset date recorded | OLS of log10(training compute) on publication date for notable models from 2010-01-01 on with known compute, copying Epoch's published filter as closely as the CSV allows; bootstrap 90% CI. | the point estimate lies outside Epoch's published 90% CI (3.7–4.6×/yr). The dataset has changed since 2024, so drift is expected and the dataset date is reported. |
| A3 | Are the extracted constants internally consistent with each source's own derived claims? | `data/sources/*.yaml` | Deterministic pytest checks, e.g. Chinchilla a = β/(α+β); DeepSeek M_opt·D_opt = C; Llama 3 predicted size at 3.8e25 FLOPs; Jones' train/test trade-off. | any check disagrees beyond the source's rounding |
| A4 | How do reported exponents compare across domains? | `data/sources/*.yaml` | Descriptive panels, split by x variable (N, D, C) and by y metric, marked reducible vs total loss. **No pooled estimate**, because setups are not commensurable. | not a hypothesis test (descriptive) |

**Not done:** we do not fit new scaling laws to model outputs, run any model, or combine exponents across incompatible setups.

## 7. Reporting
- Every number on the site, in the README and in the paper is generated from the data and results files by script.
- Negative results (failed reproductions, dropped sources, failed quotes) are reported in `reports/experiments/` and in the PRISMA-style flow counts.

## Addendum (2026-11-28): deviations from this protocol
Added after the analyses had run, in response to [review 1](reviews/review-1.md) (finding M12). The protocol above is unchanged; this section records where the work departed from it.

| # | Protocol | What was done | Consequence |
|---|---|---|---|
| D1 | §5: an independent reviewer re-checks a random 25% of each category batch after it is curated. | Not done per batch. The batches were merged and published first. A single adversarial review later checked a seeded random 25% sample drawn across all sources ([review-1-sample.json](reviews/review-1-sample.json)). | The review found critical or major data errors in sampled sources of the efficiency, modalities, test-time and RL batches. As §5 requires, all four batches, and later the remaining ones, were fully re-checked against their sources ([reviews/](reviews/)). The scripted error rate of the sample is reported on the site's methodology page and in `results/r1_review.json`. |
| D2 | §6 A1: sensitivity to the fit start year (2019, 2023, 2024), the frontier filter, and release vs. evaluation date. | The 2019 start was replaced by METR's all-time window. The release vs. evaluation date variant was not run, because the released file has release dates only. A1e (including horizons over 16 h) and the paired-bootstrap test of the window difference were added after seeing the data. | These are labelled post hoc in `results/a1_metr.json` (`post_hoc`, `not_run`) and in the A1 report. |
| D3 | §6 A2: one pre-specified fit (notable models from 2010 to the blog's date). | A2b (to today), A2c (the CSV's frontier flag) and A2d (Epoch's running top ten) were added after seeing the data. | Labelled post hoc. A2d is compared with Epoch's published frontier estimate; A2c, which uses a different frontier definition, is not. |
| D4 | §6 A3: examples include DeepSeek's M_opt·D_opt = C and Jones' train/test trade-off. | Both were missing from the first A3 run and were added after review. The tolerances of the other checks (for example "around 20" tokens per parameter) were chosen by the curator, not derived from the printed precision. | Tolerances are stated next to each test in `tests/test_consistency.py`, so readers can judge them. |
| D5 | §6 A4: panels split by x variable and y metric, marked reducible vs total loss. | The first version keyed panels by unit only and mislabelled loss-decay exponents as growth exponents. | Fixed: each form now declares an `exponent_kind` (`data/forms.yaml`), and panels are keyed by kind, resource and quantity. |
| D6 | Planned runs R2: fact-check the candidate list and write `results/candidates_check.json`. | Not run as a separate step. Every included source was verified by `atlas verify` instead. | Candidates never included were not fact-checked; `data/screening.yaml` records the items dropped during curation. |
| D7 | Order of work: literature reviews before curation. | The reviews were written after curation, from the curated data. | The reviews summarize the atlas rather than guide it. |
| D8 | §7: dropped sources and failed quotes are reported. | Items dropped during curation were not counted at first. | `data/screening.yaml` now lists them with reasons, and the flow counts in the literature review are generated from it. |

### Audit 2 (2026-11-28): further deviations
Added by the independent audit ([protocol](reviews/audit-2/protocol.md), [report](reviews/audit-2/audit-2.md)). Every change below was made after the original results were seen and is labelled post hoc in the results files.

| # | Protocol | What was done | Consequence |
|---|---|---|---|
| D9 | D2 (post hoc): a paired bootstrap tests whether the 2023-onward and 2024-onward A1 windows differ. | The audit found this bootstrap degenerate. The windows are nested and differ only by the few models released in 2023; a resample that draws none of them makes the two fits identical. That happens in more than 2.5% of resamples, so the interval's lower end is zero by construction. It is replaced by Chow's predictive-failure test of the 2023 models against the 2024-onward line, plus each model's residual in units of its prediction error and METR's own measurement error. | The earlier conclusion that the windows are "not statistically distinguishable" is withdrawn. The bootstrap result stays in `results/a1_metr.json`, flagged `degenerate`. |
| D10 | D3 (post hoc): A2d, the running top ten, is compared with Epoch's frontier estimate. | Epoch defines frontier models as those in the top ten of training compute when released. A2d ranked each model only against models from 2010 on. A2e ranks it against every earlier model in the CSV, then keeps models from 2010 to the blog's date. The frontier comparison now uses A2e, and A2d is kept as a sensitivity check. | The post hoc frontier verdict depends on this choice. Both comparisons are reported. |
| D11 | §5: A3 checks agree "within the rounding of the source". | Most A3 tests used tolerances chosen by the curator (D4). Each comparison now also evaluates the computed value over the rounding intervals of the printed inputs, by corner enumeration (`atlas.derive.rounding_checks`). A mismatch is reported only if the intervals do not overlap. | The Chinchilla Table 3 row is no longer reported as a mismatch beyond rounding. The Llama 3 mismatch is confirmed beyond rounding. Curator tolerances remain only where a source gives no precision ("approximately", "around"). |
| D12 | §5: verification establishes that a value is written in the source. | Not in the protocol: a negative control of the number matcher. Each verified constant is shifted by one unit in its last stored digit and checked against the same text (`results/verification_control.json`). | The share of shifted values that are still "found" is reported as a limitation of the verification. |
| D13 | §5: a reviewer re-checks a random 25% of each batch. | Audit 2 re-checked every source (a census), with a severity rubric fixed in advance. Its error count is reported next to review 1's sampled rate, whose sample ids were reconstructed after the review (`results/audit2_review.json`). | Review 1's sample cannot be verified as random; the census does not depend on sampling. |
| D14 | §6 A4: panels split by x variable and y metric. | The loss panels pool different loss metrics (training and validation loss, different datasets and tokenizers) under one quantity. Audit 2 split panels further by quantity (for example optimal model size, optimal data and their ratio) and gave perplexity fits their own panel. | Exponents in one panel share a resource and a quantity, not a metric definition. The panels remain descriptive and are never pooled. |
