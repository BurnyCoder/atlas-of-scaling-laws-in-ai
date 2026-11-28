# Experiments: summary of all analyses

This project trains and runs no models: the atlas is a structured literature review (no GPU, by design). Its "experiments" are analyses of published constants and released data. Each has its own folder with `experiment.md` (question, data, method, generated results, interpretation) and `learnings.md`. The protocol is [reports/preregistration.md](../preregistration.md), and departures from it are in its [addendum](../preregistration.md#addendum-2026-11-28-deviations-from-this-protocol).

## Key terms
- **Scaling law:** an empirical relationship, usually a power law, between a resource (parameters N, training tokens D, compute C, test-time samples k, time, agents) and a performance measure (loss, accuracy, time horizon).
- **Computational reproduction:** re-running the computation behind a published number on the same released data. It checks the computation, not the measurements.
- **Doubling time:** the time for a quantity growing exponentially to double, 365.25 / slope days when log₂ of the quantity is regressed on time in years.
- **Bootstrap interval:** resample the units (here, models) with replacement many times, refit each time, and take percentiles of the refitted values.
- **Paired bootstrap:** resample once and refit both compared fits on the same resample, so their shared data cancel in the difference.
- **Wilson interval:** a confidence interval for a proportion that behaves well for small samples ([Brown, Cai & DasGupta 2001](https://doi.org/10.1214/ss/1009213286)).
- **Pre-registered vs post hoc:** fixed in the protocol before the data were seen, vs. added afterwards. Post-hoc results are labelled and should be read as exploratory.
- **Consistency check:** recompute a quantity a source states about itself from the constants the atlas extracted.

## The analyses

| ID | Question | Data | Method | Pre-registered | Outcome (generated numbers in each report) | Report |
|---|---|---|---|---|---|---|
| A1 | Can METR's time-horizon doubling time be recomputed from its released file? | METR `benchmark_results_1_1.yaml` (CC BY 4.0) | OLS of log₂ horizon on release date; bootstrap over models; windows and filters; paired bootstrap of the window difference | main fit and three windows yes; A1e and the window test no | Computational reproduction: the point estimates match METR's stored ones. Window dependence is not established. | [a1-metr-reproduction](a1-metr-reproduction/experiment.md) |
| A2 | Can Epoch AI's growth rate of training compute be recomputed from its CSV? | Epoch `notable_ai_models.csv` (CC BY 4.0) | OLS of log₁₀ FLOP on date; bootstrap; date cut-off; frontier selections | main fit yes; A2b–A2d no | Inside Epoch's published interval for notable models; with Epoch's running-top-ten definition (post hoc), inside its frontier interval too. | [a2-epoch-reproduction](a2-epoch-reproduction/experiment.md) |
| A3 | Do the extracted constants reproduce what each source states about itself? | `data/sources/*.yaml` | Deterministic checks in `atlas derive consistency` and `tests/test_consistency.py` | four checks yes; the rest no | Reproduces Besiroglu et al.'s Chinchilla points; DeepSeek and Jones pass; Table 3 row, Llama 3 and two Aghajanyan fits reported. | [a3-consistency](a3-consistency/experiment.md) |
| A4 | How do reported exponents compare across domains? | `data/sources/*.yaml`, `data/forms.yaml` | Descriptive panels by declared exponent kind, resource and quantity; never pooled | yes (descriptive) | The site's [exponent atlas](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/#/tools/exponents). | `web/src/tools/exponents.ts` |
| R1 | How often is a source entry wrong in meaning, not just in digits? | a random 25% sample of sources | Adversarial review against the source text; error rate with a Wilson interval (`atlas derive review`) | replaces the per-batch spot-check (deviation D1) | Critical or major errors in a minority of sampled sources; all fixed and every batch re-checked. | [reviews/review-1.md](../reviews/review-1.md) |

## Methodology in brief
- **Data:** only released, openly licensed data files (METR, Epoch AI), committed byte-for-byte with sha256, plus the constants and tables of the curated sources.
- **No new fits to model outputs.** The analyses recompute published quantities; they do not fit new scaling laws.
- **Seeds:** every bootstrap uses seed 20261128 and 10,000 resamples, fixed in the protocol.
- **One command:** `uv run atlas derive all` writes `results/*.json`, and `uv run atlas report` regenerates every number in the reports.

## For a layman
The atlas collects the "rules of thumb" researchers have found for how AI gets better with more resources. These analyses check two things. First, when a lab publishes its data, does redoing its arithmetic give the same headline number? For METR and Epoch AI it does. Second, do the numbers the atlas copied from each paper agree with what that paper says elsewhere? Mostly yes. The few disagreements are reported, not hidden, and some turned out to be known already.
