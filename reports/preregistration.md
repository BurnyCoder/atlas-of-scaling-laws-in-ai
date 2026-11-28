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
