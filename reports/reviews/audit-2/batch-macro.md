# Audit 2: batch "macro"

**Auditor:** Claude Code (re-check agent) · **Date:** 2026-11-28 · **Findings:** [findings-macro.json](findings-macro.json)

## Sources and method
I checked all 18 sources in the batch: aiindex2026, cottier2025prices, emberson2026price, epoch2025gpt5, epoch2026eci, epoch2026models, epoch2026trends, ho2024algorithmic, hobbhahn2023hardware, kwa2025metr, metr2026q4, metr2026th11, metr2026timehorizons, owid2025scaling, sevilla2022eras, sevilla2024compute, sevilla2024scaling2030 and xiao2024densing.

For each source I read the whole normalized cached text that the verifier uses. I then checked every constant, interval, locator, quote, setup field, prose field and metadata field, plus the source's `data/candidates.csv` row, against that text. For arXiv sources I also checked the cached arXiv metadata.

Three checks used the web:
- **Epoch's analysis notebook.** It is linked from sevilla2024compute and was read through its Google Drive export.
- **METR's public analysis code** (`METR/eval-analysis-public`).
- **METR's live `benchmark_results_1_1.yaml`.** Its sha256 equals the committed file's, so the comment "excludes points with central estimate p50 > 16 hrs" is METR's own.

Two checks used the committed data:
- the dataset-based stats in metr2026timehorizons, against `data/external/metr/`;
- the CSV's frontier flag, against `data/external/epoch/notable_ai_models.csv`.

After editing, I validated every edited file with `load_selected`.

## Findings by severity
| Severity | Count | Fixed | Needs decision | No change needed |
|---|---|---|---|---|
| critical | 0 | 0 | 0 | 0 |
| major | 2 | 1 | 1 | 0 |
| minor | 22 | 15 | 7 | 0 |
| nit | 7 | 0 | 0 | 7 |

No value, sign, unit or functional form was wrong. Every constant in the batch is written in its source and means what its note says.

## Findings, one line each
- **macro-01** (minor, fixed) sevilla2024compute: the frontier note now gives Epoch's exact definition (top 10 among all models released up to the release date, ranked over every year before the 2010 cutoff), and the notable note gives n = 333.
- **macro-02** (major, needs-decision) A2 in `derive.py`. A2d's "running top ten" differs from Epoch's in three ways: it excludes pre-2010 models from the ranking, does not pool same-date models, and keeps the AlphaGo models. A2c uses the CSV flag, which is the current top-5 definition, not the 2024 top-10 one.
- **macro-03** (minor, fixed) sevilla2024compute: the post's confidence-level labels conflict (80% vs 90%). The Meta note and a new caveat now record this.
- **macro-04** (minor, fixed) sevilla2024compute: added the missing locator ref for the AlphaGo-included rate.
- **macro-05** (minor, fixed) sevilla2024compute: the expert prose said "possible slowdown", but the post reports strong evidence for one.
- **macro-06** (major, fixed) metr2026timehorizons: the caveat said the statistical critique challenges "the trend". The critique explicitly does not.
- **macro-07** (minor, fixed) metr2026timehorizons: the stats notes now state METR's SOTA filter, window, 16-hour exclusion and interval level.
- **macro-08** (minor, needs-decision) `datasets.py` and A1. The docstring cites the data file for the SOTA filter, but the rule is defined in METR's code. The series label "state of the art at release" means SOTA among METR-measured models only.
- **macro-09** (minor, fixed) metr2026th11: the setup notes now say "SOTA models" instead of "frontier models", and I added `sota_models` (11 and 17) from the comparison table.
- **macro-10** (nit, no change) kwa2025metr: the paper counts its frontier models differently in two sections. The YAML is correct.
- **macro-11** (minor, fixed) sevilla2022eras: added a caveat and a note on the paper's internal inconsistencies (Table 2 vs Table 3, and the abstract and conclusion rounding).
- **macro-12** (minor, fixed) hobbhahn2023hardware: the price-performance note now states the inflation adjustment and two-year amortization.
- **macro-13** (minor, fixed) hobbhahn2023hardware: the dashboard caveat implied that this report is not in constant dollars. It is.
- **macro-14** (minor, fixed) ho2024algorithmic: the setup notes now say the core model has no irreducible-loss term, and `eval_set` no longer says "published".
- **macro-15** (minor, fixed) epoch2026eci: the expert prose said "50% time horizon", but the page names no success level.
- **macro-16** (minor, fixed) epoch2026trends: the dashboard's "frontier" means the top-5 models. The note now says so.
- **macro-17** (minor, fixed) aiindex2026: the report body gives the industry share for notable models, not for a separate frontier set.
- **macro-18** (minor, fixed) cottier2025prices: the note now says the post does not state an inflation adjustment.
- **macro-19** (minor, fixed) emberson2026price: same as macro-18.
- **macro-20 to macro-25** (minor, needs-decision) `candidates.csv` rows:
  - epoch2025gpt5: status, date and author are outdated.
  - kwa2025metr: the title is missing "Software".
  - metr2026q4: title and first author.
  - aiindex2026: claim strength, date and author.
  - epoch2026eci: claim strength.
  - sevilla2024scaling2030: claim strength and URL path.
- **macro-26 to macro-31** (nit, no change): the six sources listed under "Checked and found correct" below.

## Methodology facts requested by the lead auditor

### Epoch (sevilla2024compute; for A2)
- **Frontier models.** The post defines them as "models that were in the top 10 of training compute when they were released" (the running top 10). Epoch's previous definition was 0.76 standard deviations above the mean of log compute in a two-year window.
- **How the notebook selects them.** `find_top_models_up_to_release`:
  - For each unique date, it takes the top 10 by FLOP among all rows dated on or before that date, so same-date models are pooled. It keeps the union.
  - It runs on all years before the filter `date > '2010-01-01'`, so pre-2010 models count in the ranking.
  - With `frontier_selection='external'`, the ranking covers all domains. The language-model and company fits rank within their subset (Tables A5 and A6, "internal").
- **Filters in the notebook:**
  - `dropna` on date and FLOP.
  - The 2010 cutoff.
  - AlphaGo Master and AlphaGo Zero are dropped when `filter_alphago_outliers=True`. That is the saved state, and its output is "96 top Notable models", which matches Table A3.
  - There is no confidence or domain filter for notable models, and the `Notability criteria` column is unused.
  - The data are a 2024-05-27 snapshot of 794 models, of which 333 notable compute estimates fall between 2010 and May 2024.
- **Fit.** OLS of log10 FLOP on date. The interval comes from 1000 bootstrap resamples of models, with `ci_width = 0.90`.
- **Current database.** Frontier is now the top 5 at release, and notability now also counts cost above $1M and more than 1M monthly users. All 114 flagged rows with compute lie in a pooled running top 5 (my computation).
- **Comparison with A2.** An Epoch-style top 10 on the committed CSV gives 108 models up to the blog date, against A2d's n = 112. There are 386 notable rows in the window, against Epoch's 333.

### METR (for A1)
Source: `eval-analysis-public`, files `generate_benchmark_results.py` and `plot/bootstrap_ci.py`.
- **SOTA rule.** `is_sota` is true when a model's p50 is at least the highest p50 among METR-measured models released on or before the same date (same-date models pooled). It is a running maximum of METR's own measurements, not an external frontier.
- **Window fits.** The window fits (`filter_sota=True`) first filter `release_date >= after_date` and then recompute SOTA inside the window.
- **Fit and interval.** OLS of ln(p50) on date, with doubling time = ln 2 / slope. The interval is the 2.5–97.5 percentile of doubling times over METR's hierarchical bootstrap (task families, tasks, runs).
- **Windows:**
  - TH1.0: `all_time` (2019-01-01 on) and `from_2023_on`.
  - TH1.1: `all_time_stitched`, a point estimate with no interval, using the TH1.0 estimates for GPT-2, davinci-002 and gpt-3.5-turbo-instruct; plus `from_2023_on` with a 95% interval.
  - The TH1.1 post also reports ≥2024 doubling times without intervals.
- **16-hour exclusion.** It appears only in the data-file comment ("excludes points with central estimate p50 > 16 hrs") and in the page notice added on May 8, 2026. The public repo, last committed on 2026-03-06, predates it.
- **Reproduction.** A1a (SOTA, ≥2023, ≤16 h) reproduces 128.69 days against METR's 128.744. Including the over-16 h point or all models gives about 124.8 days.
- **Kwa et al. (2025).** The paper fits frontier models: "12 frontier (and 4 near-frontier)". It uses OLS on log horizon with a 10,000-sample three-level bootstrap and states no explicit selection rule.

## Not checked, and why
- **The Epoch notebook's notable-model fit.** Its saved state is the frontier run, so I could not confirm whether the AlphaGo filter was on for the notable fit. Two points out of 333 make this immaterial.
- **The window behind metr2026q4's 105-day "previous TH1.1" trend.** Footnote 50 links METR's May 2026 frontier risk report, and the part of that page I could fetch did not state the window.
- **Figure-only values.** Values that appear only in figures were not needed: no constant in the batch depends on a figure.

## Checked and found correct
- **Correct with no edits:** epoch2025gpt5, epoch2026models, kwa2025metr, metr2026q4, owid2025scaling, sevilla2024scaling2030 and xiao2024densing.
- **Every value already right, edits to notes, locators or prose only:** aiindex2026, cottier2025prices, emberson2026price, epoch2026eci, epoch2026trends, ho2024algorithmic, hobbhahn2023hardware, metr2026th11, metr2026timehorizons, sevilla2022eras and sevilla2024compute.
