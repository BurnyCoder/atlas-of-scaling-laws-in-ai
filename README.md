# Atlas of Scaling Laws in AI

**An interactive, fully sourced atlas of the scaling laws reported across AI.** It covers pretraining, model architecture and efficiency, test-time (inference) compute, RL compute, agents and agent swarms, other modalities and scientific domains, macro trends, and the critiques and failure modes of all of these.

> Status: **protocol stage**. The review protocol is committed in [reports/preregistration.md](reports/preregistration.md) before any extraction or analysis. The site, data and results come next; see [reports/progress.md](reports/progress.md).

## What it is, in plain language
A *scaling law* says how much better an AI system gets when you give it more of something: a bigger model, more data, more training compute, more time to "think" at answer time, more reinforcement-learning practice, or more cooperating agents. Many of these relationships look like straight lines on log-log charts (power laws), but some saturate, bend or even reverse. This atlas collects them in one place. For each one it:
- redraws the chart from the numbers the authors published;
- quotes the source;
- links to the exact equation, table or figure;
- explains what the law means and where it stops being trustworthy.

## What it is, in expert terms
The atlas is a curated, machine-verified database: one YAML file per source. Each file records:
- the functional form and its fitted constants, with locators;
- the fit range and setup (metric and unit, parameter definition, FLOP convention);
- data points with explicit provenance (`equation`, `table`, `text`, `dataset`, `digitized`, `schematic`);
- short verbatim quotes;
- caveats and disputes linked to other sources.

A Python pipeline (uv) does the following.
- **Formulas:** generates the formula code and LaTeX from a single sympy definition per functional form.
- **Verification:** fetches every source and checks every quote and constant against its text, then commits the verdicts.
- **Reproductions:** re-derives published trends from released datasets (METR time horizons, Epoch AI compute) as small, pre-registered reproductions.
- **Export:** writes the data for a static Vite + TypeScript + Plotly site.

## Why
Scaling-law results are scattered across papers, tech reports, launch posts and social media, and they are often quoted without their fit range, units or caveats. The closest existing resources each cover one slice:
- [Epoch AI Trends](https://epoch.ai/trends) and [METR time horizons](https://metr.org/time-horizons/) track macro trends.
- [Epoch's 2023 literature review](https://epoch.ai/blog/scaling-laws-literature-review) and [Awesome-ScalingLaws](https://github.com/RZFan525/Awesome-ScalingLaws) are static lists that predate test-time and RL scaling.

None of them combines many laws with redrawn interactive charts, coverage of test-time, RL and agent scaling, and per-quote provenance.

## Methodology (summary)
- **Protocol:** [reports/preregistration.md](reports/preregistration.md) sets the inclusion criteria, extraction fields, verification thresholds and analyses A1–A4.
- **Candidates:** [data/candidates.csv](data/candidates.csv) has 135 candidate sources across 8 categories.
- **Planned runs:** [reports/planned-runs.md](reports/planned-runs.md). All runs are CPU only; no models are trained or run.
- **Plan:** [reports/plan.md](reports/plan.md).

## Repository layout (planned)
```
src/atlas/        Python pipeline: schema, load, forms codegen, fetch, verify, derive, export, report
tests/            pytest suite (schema, quote policy, verification, consistency, refits)
data/             candidates.csv, sources/*.yaml, forms.yaml, external/ (CC-BY datasets)
web/              Vite + TypeScript + Plotly site (deployed to GitHub Pages)
results/          verification verdicts and analysis outputs (generated)
reports/          protocol, plan, progress, literature reviews, experiments, reviews, paper
docs/             architecture, data schema, how to add a source
```

## To do
- [x] Scaffold, licenses, protocol
- [ ] Core pipeline and four seed entries (Chinchilla, METR, ScaleRL, o1)
- [ ] Literature reviews generated from the verified candidate list
- [ ] Eight content batches, each verified and independently spot-checked
- [ ] Comparison tools, atlas map, disagreements page, analyses A1–A4
- [ ] QA, adversarial review, paper, Hugging Face dataset

## License
Code: [MIT](LICENSE). Curated data: [CC BY 4.0](LICENSE-DATA). Quotes remain the copyright of their authors. Third-party datasets keep their own licenses.
