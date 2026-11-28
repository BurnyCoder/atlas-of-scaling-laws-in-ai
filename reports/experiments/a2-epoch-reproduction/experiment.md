# A2: Reproducing Epoch AI's growth rate of training compute

**Status:** run on 2026-11-28 · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive epoch` ([src/atlas/derive.py](../../../src/atlas/derive.py)) · **Raw results:** [results/a2_epoch.json](../../../results/a2_epoch.json)

## Question
In 2024 Epoch AI estimated that the training compute of notable AI models grows about 4–5× per year, with 4.1× (90% CI 3.7–4.6) for notable models ([Sevilla & Roldán 2024](https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year)). Can this be reproduced from Epoch's released dataset?

## Data
- Epoch AI `notable_ai_models.csv` (CC BY 4.0), downloaded 2026-11-28 and committed in [data/external/epoch/](../../../data/external/epoch/).
- Rows with a training-compute estimate and a publication date from 2010-01-01 onwards are used.

## Method (fixed in advance)
- **Fit:** ordinary least squares of log₁₀(training FLOP) on publication date in decimal years. The growth factor per year is 10^slope.
- **Uncertainty:** a bootstrap over models, with 10,000 resamples, seed 20261128, giving a 90% interval to match Epoch's published interval.
- **Main fit (A2a):** models published up to the blog's date, 2024-05-28, to approximate the data Epoch had.
- **Sensitivity:**
  - A2b: all models to the latest entry
  - A2c: models marked as frontier only
- **Falsification criterion:** the A2a estimate falls outside Epoch's published 90% interval.

## Results
<!-- BEGIN atlas:a2-results -->
| Fit | Models | Growth per year (×) | 90% CI (×) | Doubling (months) |
|---|---|---|---|---|
| A2a_notable_2010_to_blog_date | 386 | 3.79 | 3.47 – 4.16 | 6.2 |
| A2b_notable_2010_to_today | 484 | 4.28 | 4.01 – 4.60 | 5.7 |
| A2c_frontier_2010_to_today | 72 | 4.62 | 4.39 – 4.83 | 5.4 |
| Epoch AI, published (2024) |  | 4.1 | 3.7 – 4.6 |  |

Data sha256 `18edeb157374fdea1bf54d84facdde404286d349a736d400db7f09a93e9fa5de`. Method: OLS of log10(training FLOP) on publication date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 90% percentile interval.
<!-- END atlas:a2-results -->

<!-- BEGIN atlas:a2-verdict -->
**Reproduced.** Refit ×3.79/year vs published ×4.1/year (90% CI 3.7–4.6). Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.
<!-- END atlas:a2-verdict -->

## Interpretation
- **Inside the interval, but lower.** The main refit lands inside Epoch's published interval, though below its point estimate.
- **Likely sources of the gap:**
  - The dataset has been revised since 2024: models have been added retroactively and estimates updated.
  - Epoch's analysis applies notability and estimate-confidence filters that the CSV columns only partly expose.
- **The latest data is consistent with the published range.** Extending the data to the latest entry gives a growth rate inside Epoch's recommended 4–5× range.
- **Frontier models grow faster.** Restricting to frontier models gives a higher growth rate, consistent with Epoch's finding that frontier compute grows faster than that of notable models overall.

## Threats to validity
- The compute values are estimates with their own uncertainty, which this fit ignores.
- A single line through 2010–2026 can hide changes in slope between eras; see [Sevilla et al. 2022](https://arxiv.org/abs/2202.05924) on eras.
