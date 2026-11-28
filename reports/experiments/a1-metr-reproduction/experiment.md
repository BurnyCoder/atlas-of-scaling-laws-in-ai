# A1: Reproducing METR's time-horizon doubling time

**Status:** run on 2026-11-28 · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive metr` ([src/atlas/derive.py](../../../src/atlas/derive.py)) · **Raw results:** [results/a1_metr.json](../../../results/a1_metr.json)

## Question
METR reports that the length of tasks frontier agents can complete with 50% reliability doubles every few months ([METR time horizons](https://metr.org/time-horizons/), [Kwa et al. 2025](https://arxiv.org/abs/2503.14499)). Can this doubling time be reproduced from METR's own released data, and how sensitive is it to the analysis window and filters?

## Data
- METR `benchmark_results_1_1.yaml` (Time Horizon 1.1), CC BY 4.0, committed byte-for-byte in [data/external/metr/](../../../data/external/metr/). The sha256 is listed below and in [data/external/README.md](../../../data/external/README.md).
- For each model the file gives a release date, METR's 50% horizon estimate with a confidence interval, and an `is_sota` flag.
- The file also stores METR's own doubling-time estimates, which are the comparison target.

## Method
**Pre-registered** ([preregistration.md §6](../../preregistration.md)):
- **Fit:** ordinary least squares of log₂(p50 horizon in minutes) on release date in decimal years. The slope is doublings per year, and the doubling time is 365.25 / slope days.
- **Uncertainty:** a nonparametric bootstrap over models, with 10,000 resamples, seed 20261128, giving a 95% percentile interval.
- **Main window (A1a)**, matching METR's stated filter: state-of-the-art models released from 2023-01-01, excluding points whose central estimate exceeds 16 h, which METR calls unreliable.
- **Sensitivity windows:**
  - A1b: all years (the protocol named a 2019 start; METR's all-time window was used instead)
  - A1c: from 2024
  - A1d: all models, not only state of the art
- **Falsification criterion:** the A1a point estimate falls outside METR's stored 95% interval.

**Post hoc** (added after seeing the data; see the [deviations addendum](../../preregistration.md#addendum-2026-11-28-deviations-from-this-protocol)):
- A1e: including horizons above 16 h.
- **Window difference, first version (superseded):** a paired bootstrap over the 2023-onward models. Each resample refits both the 2023-onward and the 2024-onward window, giving a 95% interval for the difference in doubling time. The two windows are nested, so comparing their separate intervals would be misleading.
- **Window difference, audit 2 ([deviation D9](../../preregistration.md#audit-2-2026-11-28-further-deviations)):** the paired bootstrap turned out to be degenerate (see the results). It is replaced by Chow's predictive-failure test ([Chow 1960](https://doi.org/10.2307/1910133)). The test asks whether the models released in 2023 lie on the line fitted to the 2024-onward models: F = ((RSS_pooled − RSS_2024+) / n_2023) / (RSS_2024+ / (n_2024+ − 2)), compared with an F(n_2023, n_2024+ − 2) distribution.
  - Each 2023 model's residual is also given in units of its prediction standard error ([NIST e-Handbook §4.5.2.2](https://www.itl.nist.gov/div898/handbook/pmd/section5/pmd522.htm)), with METR's own 95% interval for that model added in quadrature. This is necessary because the F test ignores measurement error.

**Not run:** the release vs. evaluation date sensitivity, because the released file has release dates only.

## Results
<!-- BEGIN atlas:a1-results -->
| Fit | Models | Doubling time (days) | 95% CI |
|---|---|---|---|
| A1a_from_2023_sota_le16h | 14 | 128.7 | 101.5 – 154.8 |
| A1b_all_time_sota_le16h | 17 | 187.8 | 131.2 – 210.7 |
| A1c_from_2024_sota_le16h | 13 | 102.1 | 94.4 – 112.4 |
| A1d_from_2023_all_models_le16h | 22 | 124.9 | 103.9 – 147.3 |
| A1e_from_2023_sota_including_over16h | 15 | 124.7 | 100.6 – 149.2 |
| METR stored estimate, from 2023 on |  | 128.7 | 104.4 – 158.0 |
| METR stored estimate, all time (stitched) |  | 187.8 |  |

Data sha256 `aae31902b0519a4da73e16643915e5e8aca13cd3315c3aac893ce3d6dfe92ad9`. Method: OLS of log2(p50 minutes) on release date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 95% percentile interval.
<!-- END atlas:a1-results -->

<!-- BEGIN atlas:a1-window -->
Post hoc. A1a (from 2023) minus A1c (from 2024) doubling time, days: 26.5 days.
- **Paired bootstrap (superseded, degenerate):** 95% CI 0.0 to 48.9. Only 2 of the 14 models are in the 2023-onward window alone, so 10.9% of resamples contain none of them and give a difference of exactly zero. Because that share exceeds the 2.5% tail, the lower end is zero by construction: this interval cannot test whether the windows differ.
- **Chow predictive-failure test** of the 2 models released in 2023 against the 2024-onward line: F(2, 10) = 18.2, p = 0.00046; it rejects consistency at the 5% level. Residuals from the back-extrapolated 2024-onward line, in doublings: gpt_4 +2.96, gpt_4_1106_inspect +0.71. In units of prediction error plus METR's own measurement error (z): gpt_4 4.1, gpt_4_1106_inspect 1.0. The test assumes normal, equal-variance residuals and, with two early models, cannot tell a change of slope from one atypical model.
<!-- END atlas:a1-window -->

<!-- BEGIN atlas:a1-verdict -->
**Reproduced (computational).** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.
<!-- END atlas:a1-verdict -->

## Interpretation
- **The point estimate matches: a computational reproduction.** The refit's estimates for A1a and A1b coincide with the two estimates stored in METR's file. This strongly suggests METR's point estimates are this same unweighted ordinary least-squares fit on state-of-the-art models up to 16 h. It reproduces the computation on METR's own per-model estimates; it is not an independent confirmation of the underlying measurements.
- **The criterion has little power.** METR's interval is wide, so many different fits would pass it. The exact match of the point estimates is the stronger evidence.
- **The interval width is similar but not identical.** Our bootstrap resamples whole models, while METR's resamples tasks and runs hierarchically.
- **The windows differ, but the evidence rests on one model (corrected by audit 2).** Starting the fit in 2024 gives a shorter doubling time than starting it in 2023, and using all years gives a longer one.
  - An earlier version of this report said the paired bootstrap could not distinguish the 2023 and 2024 windows. That conclusion was an artifact. The windows differ only by the models released in 2023, and a resample that draws none of them makes both fits identical. Such resamples exceed the 2.5% tail, so the interval's lower end is zero whatever the data say.
  - The replacement test, Chow's predictive-failure test, rejects the hypothesis that the 2023 models lie on the 2024-onward line. The rejection is driven by GPT-4 (March 2023). It lies several doublings above the line extrapolated back from 2024, and stays far outside even after METR's own measurement error is added (the z-scores above). The November 2023 GPT-4 model is consistent with the line.
  - So the faster post-2024 trend does not extend back to early 2023. With two early models, the test cannot separate a change of slope from one atypical model. METR itself reports faster doubling for its recent windows (see the macro sources `metr2026th11` and `metr2026timehorizons`).
  - Adding models that were not state of the art, or the horizons above 16 h, changes the estimate little.
- **Small samples.** The windows contain only a dozen or so models. The trend is the slope of a line through few points, and the bootstrap intervals are correspondingly wide.

## Threats to validity
- **Selection.** Release dates and the state-of-the-art flag come from METR; the choice of which models were measured is METR's, so the series is not a complete census of frontier models.
- **Unreliable newest points.** The newest points have very wide per-model intervals, which the ordinary least-squares fit ignores (it is unweighted, as METR's point estimate appears to be).
- **Validity of the measure.** The time-horizon methodology itself is debated, e.g. [Nguyen & Fithian 2026](https://arxiv.org/abs/2610.12466).
