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
- **Window difference:** a paired bootstrap over the 2023-onward models. Each resample refits both the 2023-onward and the 2024-onward window, giving a 95% interval for the difference in doubling time. The two windows are nested, so comparing their separate intervals would be misleading.

**Not run:** the release vs. evaluation date sensitivity, because the released file has release dates only.

## Results
<!-- BEGIN atlas:a1-results -->
| Fit | Models | Doubling time (days) | 95% CI |
|---|---|---|---|
| A1a_from_2023_sota_le16h | 14 | 128.7 | 101.5 – 154.8 |
| A1b_all_time_sota_le16h | 17 | 187.8 | 131.2 – 210.7 |
| A1c_from_2024_sota_le16h | 12 | 104.7 | 96.2 – 116.3 |
| A1d_from_2023_all_models_le16h | 22 | 124.9 | 103.9 – 147.3 |
| A1e_from_2023_sota_including_over16h | 15 | 124.7 | 100.6 – 149.2 |
| METR stored estimate, from 2023 on |  | 128.7 | 104.4 – 158.0 |
| METR stored estimate, all time (stitched) |  | 187.8 |  |

Data sha256 `aae31902b0519a4da73e16643915e5e8aca13cd3315c3aac893ce3d6dfe92ad9`. Method: OLS of log2(p50 minutes) on release date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 95% percentile interval.
<!-- END atlas:a1-results -->

<!-- BEGIN atlas:a1-window -->
Post hoc, paired bootstrap: A1a (from 2023) minus A1c (from 2024) doubling time, days: 24.0 days (95% CI 0.0 to 48.9); the interval includes zero, so the two windows are not statistically distinguishable.
<!-- END atlas:a1-window -->

<!-- BEGIN atlas:a1-verdict -->
**Reproduced (computational).** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.
<!-- END atlas:a1-verdict -->

## Interpretation
- **The point estimate matches: a computational reproduction.** The refit's estimates for A1a and A1b coincide with the two estimates stored in METR's file. This strongly suggests METR's point estimates are this same unweighted ordinary least-squares fit on state-of-the-art models up to 16 h. It reproduces the computation on METR's own per-model estimates; it is not an independent confirmation of the underlying measurements.
- **The criterion has little power.** METR's interval is wide, so many different fits would pass it. The exact match of the point estimates is the stronger evidence.
- **The interval width is similar but not identical.** Our bootstrap resamples whole models, while METR's resamples tasks and runs hierarchically.
- **Window dependence is not established.** Starting the fit in 2024 gives a shorter point estimate than starting it in 2023, and using all years gives a longer one. But the paired-bootstrap interval for the 2023 vs 2024 difference includes zero (post hoc; see above), so with this few models the data do not show that the recent trend is faster. The two windows differ only by the models released in 2023 (compare the model counts of A1a and A1c). A resample that draws none of them gives a difference of exactly zero, which is why the interval's lower end sits at zero: the evidence for a difference rests on very few models. Adding models that were not state of the art, or the horizons above 16 h, changes the estimate little.
- **Small samples.** The windows contain only a dozen or so models. The trend is the slope of a line through few points, and the bootstrap intervals are correspondingly wide.

## Threats to validity
- **Selection.** Release dates and the state-of-the-art flag come from METR; the choice of which models were measured is METR's, so the series is not a complete census of frontier models.
- **Unreliable newest points.** The newest points have very wide per-model intervals, which the ordinary least-squares fit ignores (it is unweighted, as METR's point estimate appears to be).
- **Validity of the measure.** The time-horizon methodology itself is debated, e.g. [Nguyen & Fithian 2026](https://arxiv.org/abs/2610.12466).
