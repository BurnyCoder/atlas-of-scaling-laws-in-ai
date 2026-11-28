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
- A2d: a running top ten by training compute (a model is kept if, at its publication date, it is among the ten most compute-intensive models released so far), from 2010 to the blog's date. It ranks each model only against models from 2010 on, so the first models of the 2010s count as top ten trivially.
- A2e (audit 2, [deviation D10](../../preregistration.md#audit-2-2026-11-28-further-deviations)): Epoch's published definition, read literally. Epoch selects models "in the top 10 of training compute when they were released" (cached text of `sevilla2024compute`). A2e ranks each model against every earlier model in the CSV, including those before 2010, and then keeps models from 2010 to the blog's date. A2e is compared with Epoch's published frontier estimate; A2d is kept as a sensitivity check.

## Results
<!-- BEGIN atlas:a2-results -->
| Fit | Models | Growth per year (×) | 90% CI (×) | Doubling (months) |
|---|---|---|---|---|
| A2a_notable_2010_to_blog_date | 386 | 3.79 | 3.47 – 4.16 | 6.2 |
| A2b_notable_2010_to_today | 484 | 4.28 | 4.01 – 4.60 | 5.7 |
| A2c_frontier_2010_to_today | 72 | 4.62 | 4.39 – 4.83 | 5.4 |
| A2d_running_top10_2010_to_blog_date | 112 | 5.02 | 4.73 – 5.30 | 5.2 |
| A2e_running_top10_full_history_2010_to_blog_date | 107 | 4.84 | 4.59 – 5.10 | 5.3 |
| Epoch AI, published (2024) |  | 4.1 | 3.7 – 4.6 |  |

Data sha256 `18edeb157374fdea1bf54d84facdde404286d349a736d400db7f09a93e9fa5de`. Method: OLS of log10(training FLOP) on publication date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 90% percentile interval.
<!-- END atlas:a2-results -->

<!-- BEGIN atlas:a2-frontier -->
- Post hoc: A2e (running top ten among all earlier models, 2010 to the blog date) vs Epoch's published frontier estimate: ×4.84/year (90% CI 4.59–5.10) vs published ×5.3 (4.9–5.7): **not reproduced** (the intervals overlap).
- Post hoc: A2d (running top ten among models from 2010 on, to the blog date) vs Epoch's published frontier estimate: ×5.02/year (90% CI 4.73–5.30) vs published ×5.3 (4.9–5.7): **reproduced** (the intervals overlap).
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
- **Frontier models grow faster, but the frontier check is fragile (corrected by audit 2).** Every running-top-ten fit grows faster than the notable-model fit.
  - Ranked against all earlier models (A2e, the literal reading of Epoch's definition), the growth rate lies just below Epoch's published frontier interval, though the two intervals overlap.
  - Ranked only against models from 2010 on (A2d), it lies inside the interval. An earlier version of this report used A2d alone and called the frontier estimate reproduced.
  - Both fits are post hoc. The verdict turns on a selection detail and on revisions to the CSV since 2024, so the frontier estimate is neither clearly reproduced nor clearly contradicted.
  - The CSV's frontier flag (A2c) gives a value outside that interval. It selects a different set of models and runs to today, so it does not test the published estimate.
- **Low power.** As with A1, the criterion (a point estimate inside a published interval) would be met by a range of fits; it rules out gross disagreement, not small differences.

## Threats to validity
- The compute values are estimates with their own uncertainty, which this fit ignores.
- A single line through 2010–2026 can hide changes in slope between eras; see [Sevilla et al. 2022](https://arxiv.org/abs/2202.05924) on eras.
