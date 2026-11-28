---
title: "An Atlas of Scaling Laws in AI: A Verified, Interactive Survey of Pretraining, Test-Time, RL and Agent Scaling"
author: 'Libor "Burny" Burian'
date: "28 November 2026"
abstract: |
  Scaling laws describe how AI systems improve with model size, data, training compute, test-time compute, reinforcement-learning compute and the number of cooperating agents. Results are scattered across papers, technical reports and model-release posts, are often quoted without their fitted range or units, and are rarely checked against their sources. We present an atlas of scaling laws: a curated database of sources spanning eight areas, an interactive website that redraws every law from its published constants or data, and a pipeline that checks every quote, constant and tabulated value against the source text. Each functional form is written once symbolically and generates both the displayed equation and the evaluated code; figure-only results are digitized reproducibly, including log axes without tick labels. Two pre-registered reproductions succeed: METR's doubling time of agent time horizons and Epoch AI's growth rate of training compute are recovered from the released data. Consistency checks surface inconsistencies inside published sources, including the Chinchilla Approach 3 interval, Llama 3's printed allocation constants, and implausible absolute losses implied by several mixed-modal fits. The atlas, its data and code are public.
---

# Introduction

Scaling laws are among the most consequential empirical regularities in machine learning. Since power laws in data were observed across tasks [@hestness2017] and in language-model loss across parameters, data and compute [@kaplan2020], they have guided how compute is allocated between model size and data [@hoffmann2022], how test-time compute is spent [@snell2024; @brown2024monkeys], and how far reinforcement learning on language models can be pushed [@khatri2025scalerl]. Newer claims concern agents: how performance changes with the number of cooperating agents [@kim2025agentsystems] and how the length of tasks agents can complete grows over time [@kwa2025metr].

The evidence base has three problems. It is scattered across peer-reviewed papers, preprints, technical reports and product announcements. It is often quoted without the conditions under which a law was fitted (data range, units, parameter definitions), so extrapolations are presented as findings. And it is rarely checked: disputes over published constants [@besiroglu2024] and discrepancies between laws [@porian2024; @pearce2024] show that transcribed numbers and fitting choices matter.

This paper describes an atlas that addresses all three. Our contributions are:

1. **A verified database** of scaling-law sources in eight areas (pretraining, architecture and efficiency, test-time compute, RL compute, agents and swarms, other modalities, macro trends, limits and critiques), with explicit provenance for every number.
2. **An interactive website** that redraws each law from its constants, distinguishes the fitted range from extrapolation, overlays related laws, and provides an overview of the most important laws on one page.
3. **A verification and reproduction pipeline**: automated checks of quotes, constants and metadata against the sources; reproducible digitization of figures; pre-registered reproductions of two widely cited trend estimates; and consistency checks that recompute each source's own derived claims.

# Background

A scaling law relates a resource $x$ to a performance measure $y$. The simplest form is a power law $y = (x_c/x)^{\alpha}$, a straight line on log-log axes [@kaplan2020]. Most fitted laws add an irreducible term, $y = L_\infty + (x_0/x)^{\alpha}$ [@henighan2020], or combine resources, as in the Chinchilla form $L(N, D) = E + A/N^{\alpha} + B/D^{\beta}$ for parameters $N$ and tokens $D$ [@hoffmann2022]. Saturating forms appear where performance has a ceiling, such as sigmoids in RL compute [@khatri2025scalerl] and exponentiated power laws for coverage under repeated sampling [@brown2024monkeys; @schaeffer2025monkeys]. Laws can also break or bend [@caballero2022]. Fitting choices strongly affect the result [@li2025misfitting; @choshen2024].

# Method

## Protocol and inclusion

We followed a pre-registered protocol in the spirit of PRISMA 2020 [@page2021prisma]. Inclusion rules, extraction fields, verification thresholds and the quantitative analyses were committed to the public repository before any extraction. Candidates came from three independent web surveys covering training-side laws, test-time and RL compute, and agents, macro trends and existing aggregators. A source was included if it reports a quantitative relationship between a scaled resource and a metric for an AI system: a fitted law, a measured trend or a quantitative observation. Every candidate was curated:

<!-- BEGIN atlas:candidate-flow -->
| Stage | Count |
|---|---|
| Candidates from the seed search | 135 |
| Included (candidate ids) | 135 |
| Included sources added during curation (not in the candidate list) | 0 |
| Candidates not included | 0 |
<!-- END atlas:candidate-flow -->

## Data model and provenance

Each source is one YAML file validated against a schema. A *law* records:

- its functional form, as a key into a registry of symbolic forms;
- its constants, each with a locator (equation, table, figure, section) and the reported uncertainty;
- the axes, with units and the fitted range;
- the experimental setup: metric and unit, evaluation set, whether parameters include embeddings or count only active experts, FLOP convention, and whether the loss is total or reducible.

Every plotted point carries a provenance level: *equation*, *table*, *text*, *dataset* (an official release), *digitized* (read from a figure with a calibration file) or *schematic* (unlabelled axes, shape only). On the site, each level has its own marker shape, so provenance never depends on colour. Explanatory prose may not contain hand-typed numbers; numbers enter prose only through templates resolved from stored constants, and this rule is checked automatically. Quotes are short and attributed. Sources that are not openly licensed get one quote of at most fifteen words; openly licensed sources get up to three quotes of at most forty words.

## Single source of truth for equations

Each functional form is written once as a SymPy expression [@meurer2017sympy]. From it the pipeline generates the LaTeX shown on the site, the TypeScript evaluator that draws the curve, and a Python function used to compute golden values; a test checks the generated TypeScript against them. The displayed equation is therefore, by construction, the equation evaluated.

## Verification

![Architecture of the pipeline. Curated inputs are validated, verified against the sources and exported; every number in the website, README and this paper is generated from the data and results files.](../../docs/images/architecture.svg){width=100%}

For each source the pipeline retrieves the text: for arXiv papers, the pinned version's HTML (falling back to ar5iv and then the PDF); for other pages, a plain request, then a headless browser, then the Wayback Machine. It then checks:

- **Quotes.** Each quote must appear verbatim after typographic normalisation. A near match counts only if every digit is identical.
- **Constants and tabulated values.** Each must be written in the source text, including scientific notation in LaTeX math, scale words ("1.5 Trillion") and padded decimals.
- **Small whole numbers.** These are only convincing when words describing them appear nearby. Otherwise they are flagged as weak.
- **arXiv metadata.** Title, first author, first-version date, license and pinned version must agree with arXiv's records.

Verdicts are stored per item with a hash of the checked content, so editing a value invalidates its verdict, and continuous integration fails if any item lacks a passing verdict:

<!-- BEGIN atlas:verification-statuses -->
| Verdict | Items |
|---|---|
| found | 1330 |
| manual | 18 |
| verbatim | 225 |
| weak | 14 |
<!-- END atlas:verification-statuses -->

## Reproducible digitization

Some results exist only as figures. A calibration file records the figure's URL and hash, the pixel bands of the axis ticks and their values. A script detects tick marks and markers and converts pixels to data. When a logarithmic axis carries no numbers but shows the standard minor ticks at $\log_{10} 2, \dots, \log_{10} 9$, the decade length is inferred from the tick pattern, so ratios along that axis are recoverable. The method recovers a synthetic figure with known ground truth, and on OpenAI's o1 launch chart [@openai2024o1] the highest digitized point agrees with the score stated in the post's text.

# The atlas

<!-- BEGIN atlas:atlas-counts -->
| Quantity | Count |
|---|---|
| Sources | 135 |
| Featured sources (full explorers) | 59 |
| Laws and measurements | 297 |
| Fitted constants and reported statistics | 1160 |
| Verbatim quotes | 225 |
| Functional forms (sympy) | 32 |
| Checked items passing verification | 1587 / 1587 |
<!-- END atlas:atlas-counts -->

<!-- BEGIN atlas:chapter-counts -->
| Chapter | Sources | Featured | Laws |
|---|---|---|---|
| Pretraining | 19 | 10 | 60 |
| Architecture & efficiency | 10 | 8 | 29 |
| Test-time compute | 23 | 9 | 44 |
| RL compute | 15 | 5 | 44 |
| Agents & swarms | 20 | 8 | 38 |
| Other modalities & domains | 14 | 8 | 48 |
| Macro trends | 18 | 9 | 19 |
| Limits, critiques & safety | 16 | 2 | 15 |
<!-- END atlas:chapter-counts -->

![The atlas map: every source by publication date and chapter. Marker shape encodes claim strength; large markers are featured sources with full interactive explorers.](figures/atlas-map.svg){width=100%}

The website offers an overview page with the most important laws as interactive tiles, an atlas map, chapter pages, a page per source with law explorers, cross-source tools, a page of disagreements between sources, a searchable source table with BibTeX export, and a methodology page.

## Pretraining and efficiency

The correction of Kaplan et al.'s allocation [@kaplan2020] towards Chinchilla's [@hoffmann2022] is one of the clearest stories in the atlas. Porian et al. [@porian2024] change one aspect of Kaplan's setup at a time, and the compute-optimal model-size exponent falls step by step towards Chinchilla's value. Pearce and Song [@pearce2024] attribute much of the gap to parameter counting that excludes embeddings at small scale. Industrial reports add laws for learning rate and batch size [@deepseek2024llm], token counts [@llama3-2024] and data-to-parameter ratios under different schedules [@hu2024minicpm], and refined loss surfaces [@li2025farseer]. Laws for mixtures of experts [@clark2022; @krajewski2024; @ludziejewski2025; @tian2025ling], precision [@kumar2024], distillation [@busbridge2025], repeated data [@muennighoff2023] and transfer [@hernandez2021] extend the picture.

![From Kaplan to Chinchilla: the compute-optimal model-size exponent after each correction of the training setup [@porian2024], relative to a reference compute.](figures/porian-steps.svg){width=90%}

![Compute-optimal tokens per parameter implied by each published Chinchilla-form fit under $C = 6ND$, with Chinchilla's tabulated allocations.](figures/compute-optimal.svg){width=90%}

## Test-time and RL compute

Accuracy grows with test-time compute through longer reasoning, sampling, voting, search and verification [@openai2024o1; @snell2024; @wu2024inference; @singhi2025]. Coverage under repeated sampling grows roughly log-linearly [@brown2024monkeys], a consequence of heavy-tailed per-problem success rates [@schaeffer2025monkeys]. Board games gave an early exchange rate between train-time and test-time compute [@jones2021]. RL on language models follows saturating curves whose ceiling and efficiency depend on design choices [@khatri2025scalerl]. Larger models learn more per unit of RL compute [@tan2025rlpost], while whether RL adds reasoning ability beyond the base model is disputed [@yue2025rlvr; @liu2025prorl].

![ScaleRL: saturating sigmoid fits of mean pass rate against RL compute for recipe variants [@khatri2025scalerl]. The starting reward is not reported and is set to zero.](figures/scalerl-overlay.svg){width=90%}

![OpenAI o1: AIME accuracy against test-time compute, digitized from the launch post. The x axis has no numbers in the source and is expressed in decades above the first point, inferred from the minor ticks.](figures/o1-test-time.svg){width=80%}

## Agents and macro trends

Evidence on scaling the number of agents is mixed. Ensembles of samples improve with size [@li2024moreagents], debate's gains are largely explained by voting [@choi2025debatevote], and predictive models of agent systems show that coordination overhead grows with team size [@kim2025agentsystems]. Industrial systems report large gains from parallel sub-agents [@anthropic2025multiagent]. The length of tasks agents can complete doubles every few months [@kwa2025metr; @metr2026timehorizons], training compute of notable models grows several-fold per year [@sevilla2024compute], and algorithmic progress halves the compute needed for fixed performance within months [@ho2024algorithmic].

# Reproductions and consistency checks

## A1: METR's doubling time

We refitted the doubling time of the 50% time horizon from METR's released data file by ordinary least squares on the logarithm of the horizon against release date, using METR's filters (state-of-the-art models, horizons up to sixteen hours). We bootstrapped over models with a fixed seed.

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

![METR's time horizons with the atlas's refit of the doubling time for the main window; dashed beyond the last fitted model.](figures/time-horizons.svg){width=90%}

## A2: Epoch AI's compute growth

We refitted the growth rate of training compute of notable models from Epoch AI's released CSV, restricted to models published before Epoch's 2024 analysis.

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

## A3: Consistency of published constants

<!-- BEGIN atlas:a3-findings -->
| Check | Computed | Stated in the source |
|---|---|---|
| Chinchilla a = β/(α+β), printed (rounded) constants | 0.4516 | Table 2 prints 0.46 |
| Chinchilla a = β/(α+β), unrounded constants | 0.4565 | printed next to them: 0.454 |
| Replication a = β/(α+β) | 0.5126 | printed: 0.5126 |
| Tokens per parameter at Chinchilla budget: printed constants | 92.6 | replication paper: approximately 70 |
| Tokens per parameter at Chinchilla budget: unrounded constants | 59.1 | replication paper: approximately 70 |
| Tokens per parameter at Chinchilla budget: replication fit | 18.4 | replication paper: around 20 |
| ScaleRL asymptote spread across fit windows | 0.010 | stated margin ±0.02 |
| o1 highest digitized test-time point (%) | 74.88 | text: 74.0 |
| Llama 3 tokens at the flagship budget from the printed (alpha, A) | 1.05e+13 | stated extrapolation: 1.655e+13 |
| Chinchilla Table 3, 6ND / C for the 400M row | 1.000 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 1B row | 1.002 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 10B row | 1.000 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 67B row | 1.047 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 175B row | 1.009 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 280B row | 1.001 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 520B row | 1.001 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 1T row | 1.002 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 10T row | 0.998 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |

| Chinchilla-form fit | largest N fitted | largest D fitted | E | reducible loss there | ratio to E | verdict |
|---|---|---|---|---|---|---|
| aghajanyan2023/image-text | 3e+10 | 1e+11 | 2.47 | 58.316 | 23.61 | implausible |
| aghajanyan2023/image | 3e+10 | 1e+11 | 2.84 | 47.335 | 16.67 | implausible |
| aghajanyan2023/code | 3e+10 | 1e+11 | 0.16 | 1.435 | 8.97 | implausible |
| aghajanyan2023/text | 3e+10 | 1e+11 | 2.42 | 13.961 | 5.77 | implausible |
| aghajanyan2023/speech-text | 3e+10 | 1e+11 | 2.69 | 0.617 | 0.23 | plausible |
| hoffmann2022/parametric-loss | 1.6e+10 | 5e+11 | 1.69 | 0.356 | 0.21 | plausible |
| besiroglu2024/hoffmann-unrounded | 1.6e+10 | 5e+11 | 1.6934 | 0.331 | 0.20 | plausible |
| aghajanyan2023/speech | 3e+10 | 1e+11 | 3.02 | 0.557 | 0.18 | plausible |
| besiroglu2024/replication-fit | 1.6e+10 | 5e+11 | 1.8172 | 0.246 | 0.14 | plausible |
| aghajanyan2023/molecules | 3e+10 | 1e+11 | 2.39 | 0.282 | 0.12 | plausible |
<!-- END atlas:a3-findings -->

These checks recompute derived quantities from the extracted constants and compare them with what each source states. They found:

- Chinchilla's Approach 3 interval does not contain the exponent implied by the unrounded constants.
- One row of Chinchilla's Table 3 departs from $C = 6ND$.
- The tokens per parameter implied by the parametric fit is highly sensitive to rounding.
- Llama 3's printed allocation constants do not reproduce the paper's own extrapolation.
- Four of Aghajanyan et al.'s printed uni-modal fits [@aghajanyan2023] imply reducible losses several times the irreducible term at the largest scales studied.

The last two checks were added after the protocol was written and are reported as post-hoc. The mismatches are reported on the source pages; the data are not adjusted.

# Disagreements

![Reported doubling times of agent time horizons over time, with the atlas's refits of METR's data for different windows.](figures/horizon-doublings.svg){width=90%}

The atlas records disputes as links between sources:

- Kaplan vs Chinchilla, and the reconciliations [@porian2024; @pearce2024]
- Chinchilla's Approach 3 vs its replication [@besiroglu2024]
- emergent abilities vs metric artefacts [@wei2022; @schaeffer2023]
- RL vs base models at large $k$ [@yue2025rlvr; @liu2025prorl]
- debate vs voting [@du2023debate; @choi2025debatevote]
- routed vs fine-grained experts [@clark2022; @krajewski2024]

METR's own estimate of the doubling time of agent time horizons has shortened across task suites and updates [@kwa2025metr; @metr2026th11; @metr2026q4], and our refits show how strongly it depends on the window.

# Related work

Epoch AI's trend dashboards and its 2023 literature review [@villalobos2023], METR's time-horizon page [@metr2026timehorizons], surveys of scaling-law practice [@li2025misfitting; @sengupta2025upscale] and the Stanford AI Index [@aiindex2026] each cover part of this space. The atlas differs in combining four things: many laws redrawn interactively from their constants; test-time, RL and agent scaling alongside pretraining; per-item provenance with automated verification; and reproductions from released data.

# Discussion and limitations

The atlas verifies that quotes and numbers appear in their sources, not that they were attached to the right meaning. An independent adversarial review checked a random quarter of the sources for meaning (`reports/reviews/`). Several further limitations remain:

- **Vendor reports.** Much of the evidence on test-time and agent scaling is reported by developers about their own systems, often only as figures, and is flagged as such.
- **Post-cutoff sources.** Sources published after June 2026 were verified only by fetching them.
- **Incommensurable exponents.** Exponents from different setups are not pooled, because data, tokenizers, parameter definitions and losses differ.
- **Selection.** Inclusion depends on the seed search; non-English and unpublished industrial results are under-represented.
- **Small numbers.** Small whole numbers remain weaker evidence even with the context check.

# Conclusion

An atlas that treats every number as data with provenance makes scaling laws easier to compare, harder to misquote and possible to check. Two widely cited trends were reproduced from released data, and the checks found inconsistencies inside published sources that the literature had not flagged. The atlas, its dataset and its code are public, and every number in this paper was generated by the pipeline from those files.

# Availability

- Website: <https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/>
- Code and data: <https://github.com/BurnyCoder/atlas-of-scaling-laws-in-ai>
- Dataset: <https://huggingface.co/datasets/BurnyCoder/atlas-of-scaling-laws-in-ai>

# AI statement

Claude Code (Anthropic) wrote this codebase and paper, following an exact specification provided by the human author, who directed the work. Human cleanup and rewriting are in progress.

# References
