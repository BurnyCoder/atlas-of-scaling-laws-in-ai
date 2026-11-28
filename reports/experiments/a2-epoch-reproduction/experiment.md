# A2: Reproducing Epoch AI's growth rate of training compute

**Status:** run on 2026-11-28 · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive epoch` ([src/atlas/derive.py](../../../src/atlas/derive.py)) · **Raw results:** [results/a2_epoch.json](../../../results/a2_epoch.json)

## Question
In 2024 Epoch AI estimated growth rates per year for the training compute of notable AI models and, separately, of frontier models (the running top ten by training compute) ([Sevilla & Roldán 2024](https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year)). The published values, read from the verified source entry `sevilla2024compute`, are in the tables below. Can they be reproduced from Epoch's released dataset?

## Data
- Epoch AI `notable_ai_models.csv` (CC BY 4.0), downloaded 2026-11-28 and committed in [data/external/epoch/](../../../data/external/epoch/).
- Rows with a training-compute estimate and a publication date from 2010-01-01 onwards are used.

## Method
**Pre-registered** ([preregistration.md §6](../../preregistration.md)):
- **Fit:** ordinary least squares of log₁₀(training FLOP) on publication date in decimal years. The growth factor per year is 10^slope.
- **Uncertainty:** a bootstrap over models, with 10,000 resamples, seed 20261128, giving a 90% interval to match Epoch's published interval.
- **Main fit (A2a):** models published up to the blog's date, 2024-05-28, to approximate the data Epoch had.
- **Falsification criterion:** the A2a estimate falls outside Epoch's published 90% interval.

**Post hoc** (added after seeing the data; see the [deviations addendum](../../preregistration.md#addendum-2026-11-28-deviations-from-this-protocol)):
- A2b: all notable models to the latest entry.
- A2c: models carrying the CSV's `Frontier model` flag, to the latest entry. This flag is not Epoch's published frontier definition, so A2c is not compared with the published frontier estimate.
- A2d: Epoch's published frontier definition, the running top ten by training compute (a model is kept if, at its publication date, it is among the ten most compute-intensive models released so far), from 2010 to the blog's date. A2d is compared with Epoch's published frontier estimate.

## Results
<!-- BEGIN atlas:a2-results -->
| Fit | Models | Growth per year (×) | 90% CI (×) | Doubling (months) |
|---|---|---|---|---|
| A2a_notable_2010_to_blog_date | 386 | 3.79 | 3.47 – 4.16 | 6.2 |
| A2b_notable_2010_to_today | 484 | 4.28 | 4.01 – 4.60 | 5.7 |
| A2c_frontier_2010_to_today | 72 | 4.62 | 4.39 – 4.83 | 5.4 |
| A2d_running_top10_2010_to_blog_date | 112 | 5.02 | 4.73 – 5.30 | 5.2 |
| Epoch AI, published (2024) |  | 4.1 | 3.7 – 4.6 |  |

Data sha256 `18edeb157374fdea1bf54d84facdde404286d349a736d400db7f09a93e9fa5de`. Method: OLS of log10(training FLOP) on publication date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 90% percentile interval.
<!-- END atlas:a2-results -->

<!-- BEGIN atlas:a2-frontier -->
Post hoc: A2d (running top ten to the blog date) vs Epoch's published frontier estimate: ×5.02/year (90% CI 4.73–5.30) vs published ×5.3 (4.9–5.7): **reproduced**.
<!-- END atlas:a2-frontier -->

<!-- BEGIN atlas:a2-verdict -->
**Reproduced.** Refit ×3.79/year vs published ×4.1/year (90% CI 3.7–4.6). Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.
<!-- END atlas:a2-verdict -->

## Interpretation
- **Inside the interval, but lower.** The main refit lands inside Epoch's published interval, though below its point estimate.
- **Likely sources of the gap:**
  - The dataset has been revised since 2024: models have been added retroactively and estimates updated.
  - Epoch's analysis applies notability and estimate-confidence filters that the CSV columns only partly expose.
- **The latest data is consistent with the published range.** Extending the data to the latest entry gives a growth rate inside Epoch's recommended 4–5× range.
- **Frontier models grow faster.** With Epoch's own frontier definition (A2d, post hoc) the growth rate is higher than for notable models and lies inside Epoch's published frontier interval. The CSV's frontier flag (A2c) gives a value outside that interval; it selects a different set of models and runs to today, so it does not test the published estimate.
- **Low power.** As with A1, the criterion (a point estimate inside a published interval) would be met by a range of fits; it rules out gross disagreement, not small differences.

## Threats to validity
- The compute values are estimates with their own uncertainty, which this fit ignores.
- A single line through 2010–2026 can hide changes in slope between eras; see [Sevilla et al. 2022](https://arxiv.org/abs/2202.05924) on eras.
