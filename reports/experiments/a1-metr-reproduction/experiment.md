# A1: Reproducing METR's time-horizon doubling time

**Status:** run on 2026-11-28 · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive metr` ([src/atlas/derive.py](../../../src/atlas/derive.py)) · **Raw results:** [results/a1_metr.json](../../../results/a1_metr.json)

## Question
METR reports that the length of tasks frontier agents can complete with 50% reliability doubles every few months ([METR time horizons](https://metr.org/time-horizons/), [Kwa et al. 2025](https://arxiv.org/abs/2503.14499)). Can this doubling time be reproduced from METR's own released data, and how sensitive is it to the analysis window and filters?

## Data
- METR `benchmark_results_1_1.yaml` (Time Horizon 1.1), CC BY 4.0, committed byte-for-byte in [data/external/metr/](../../../data/external/metr/). The sha256 is listed below and in [data/external/README.md](../../../data/external/README.md).
- For each model the file gives a release date, METR's 50% horizon estimate with a confidence interval, and an `is_sota` flag.
- The file also stores METR's own doubling-time estimates, which are the comparison target.

## Method (fixed in advance)
- **Fit:** ordinary least squares of log₂(p50 horizon in minutes) on release date in decimal years. The slope is doublings per year, and the doubling time is 365.25 / slope days.
- **Uncertainty:** a nonparametric bootstrap over models, with 10,000 resamples, seed 20261128, giving a 95% percentile interval.
- **Main window (A1a)**, matching METR's stated filter: state-of-the-art models released from 2023-01-01, excluding points whose central estimate exceeds 16 h, which METR calls unreliable.
- **Sensitivity windows:**
  - A1b: all years
  - A1c: from 2024
  - A1d: all models, not only state of the art
  - A1e: including horizons above 16 h
- **Falsification criterion:** the A1a point estimate falls outside METR's stored 95% interval.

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

<!-- BEGIN atlas:a1-verdict -->
**Reproduced.** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models using only per-model estimates.
<!-- END atlas:a1-verdict -->

## Interpretation
- **The point estimate matches.** The refit's estimates for A1a and A1b coincide with the two estimates stored in METR's file. This strongly suggests METR's point estimates are this same ordinary least-squares fit on state-of-the-art models up to 16 h. This is a reproduction of the computation, not an independent confirmation of the underlying measurements.
- **The interval width is similar but not identical.** Our bootstrap resamples whole models, while METR's resamples tasks and runs hierarchically.
- **The estimate depends on the window.** Starting the fit in 2024 gives a markedly shorter doubling time than starting it in 2023 or using all years. Adding models that were not state of the art, or the horizons above 16 h, changes it little.
- **Small samples.** The windows contain only a dozen or so models. The trend is the slope of a line through few points, and the bootstrap intervals are correspondingly wide.

## Threats to validity
- **Selection.** Release dates and the state-of-the-art flag come from METR; the choice of which models were measured is METR's, so the series is not a complete census of frontier models.
- **Unreliable newest points.** The newest points have very wide per-model intervals, which the ordinary least-squares fit ignores (it is unweighted, as METR's point estimate appears to be).
- **Validity of the measure.** The time-horizon methodology itself is debated, e.g. [Nguyen & Fithian 2026](https://arxiv.org/abs/2610.12466).
