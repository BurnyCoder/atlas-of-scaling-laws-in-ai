---
title: "An Atlas of Scaling Laws in AI: A Source-Checked, Interactive Survey of Pretraining, Test-Time, RL and Agent Scaling"
author: 'Libor "Burny" Burian'
date: "28 November 2026"
abstract: |
  Scaling laws describe how AI systems improve with model size, data, training compute, test-time compute, reinforcement-learning compute and the number of cooperating agents. Results are scattered across papers, technical reports and model-release posts, are often quoted without their fitted range or units, and are rarely checked against their sources. We present an atlas of scaling laws: a curated database of sources spanning eight areas, an interactive website that redraws every law from its published constants or data, and a pipeline that checks that every quote, constant and tabulated value appears in the source text. Each functional form is written once symbolically and generates both the displayed equation and the evaluated code; figure-only results are digitized reproducibly, including log axes without tick labels. Text matching cannot check meaning, and a negative control shows it often cannot tell a one-digit slip from the right value. So the sources were also read for meaning, first in a sampled review and then in an independent audit of every source. The audit found no wrong constant, but critical or major errors in setup, ranges or prose in a minority of data files, and errors in the analyses, all of which were fixed. Two pre-registered computational reproductions recover METR's doubling time of agent time horizons and Epoch AI's growth rate of training compute from the released data, with low-power criteria; a post hoc check of Epoch's frontier estimate is fragile. Consistency checks that compare rounding intervals reproduce known issues with Chinchilla's constants and pass the pre-registered DeepSeek and Jones checks. They also show that Llama 3's printed allocation constants cannot reproduce its own extrapolation even within rounding, and that a mixed-modal paper's printed constants are inconsistent whether read as losses or as perplexities. The atlas, its data and code are public.
---

# Introduction

Scaling laws are among the most consequential empirical regularities in machine learning. Since power laws in data were observed across tasks [@hestness2017] and in language-model loss across parameters, data and compute [@kaplan2020], they have guided how compute is allocated between model size and data [@hoffmann2022], how test-time compute is spent [@snell2024; @brown2024monkeys], and how far reinforcement learning on language models can be pushed [@khatri2025scalerl]. Newer claims concern agents: how performance changes with the number of cooperating agents [@kim2025agentsystems] and how the length of tasks agents can complete grows over time [@kwa2025metr].

The evidence base has three problems. It is scattered across peer-reviewed papers, preprints, technical reports and product announcements. It is often quoted without the conditions under which a law was fitted (data range, units, parameter definitions), so extrapolations are presented as findings. And it is rarely checked: disputes over published constants [@besiroglu2024] and discrepancies between laws [@porian2024; @pearce2024] show that transcribed numbers and fitting choices matter.

This paper describes an atlas that addresses all three. Our contributions are:

1. **A curated database** of scaling-law sources in eight areas (pretraining, architecture and efficiency, test-time compute, RL compute, agents and swarms, other modalities, macro trends, limits and critiques), with explicit provenance for every number and automated checks that each quote and value appears in its source.
2. **An interactive website** that redraws each law from its constants, draws it solid only inside the fitted range its source states (dashed beyond, dotted where no range is stated), overlays related laws, and provides an overview of the most important laws on one page.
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
| Items left out within included sources (curation; see data/screening.yaml) | 8 |
| Items left out within included sources (recheck; see data/screening.yaml) | 4 |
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
- **Common numbers.** Small whole numbers and decimals with at most two significant digits occur everywhere in a paper. They are only convincing when words describing them appear nearby; otherwise they are flagged as weak.
- **arXiv metadata.** Title, first author, first-version date, license and pinned version must agree with arXiv's records.

Values the script cannot read, in equation images or figures, are checked by hand and marked *manual*. Verdicts are stored per item with a hash of the checked content, so editing a value invalidates its verdict, and continuous integration fails if any item lacks a passing verdict:

<!-- BEGIN atlas:verification-statuses -->
| Verdict | Items |
|---|---|
| found | 1290 |
| manual | 24 |
| verbatim | 226 |
| weak | 106 |
<!-- END atlas:verification-statuses -->

**What a verdict is worth (post hoc).** A *found* verdict means the value is written somewhere in the text, not at its cited location. As a negative control, every constant found by the script was shifted by one unit in its last stored digit, and the same matcher was run on the same text:

<!-- BEGIN atlas:verification-control -->
| Constants | Perturbed values also found | Share | Items with at least one perturbed value found |
|---|---|---|---|
| All constants found by the matcher | 742 / 2326 | 32% | 41% |
| Common numbers (small whole numbers, short decimals) | 551 / 1000 | 55% | 67% |
| Other numbers | 191 / 1326 | 14% | 22% |

Post hoc (audit 2): each constant with a found or weak verdict was shifted by one unit in its last stored digit, both ways, and the same matcher was run on the same cached text. The share estimates how often a one-digit transcription error would still pass verification.
<!-- END atlas:verification-control -->

Verification therefore excludes invented numbers and gross transcription errors. It often cannot tell a one-digit slip from the correct value, especially for common numbers, so exact digits and meaning rest on the reviews (see Discussion).

## Reproducible digitization

Some results exist only as figures. A calibration file records the figure's URL and hash, the pixel bands of the axis ticks and their values. A script detects tick marks and markers and converts pixels to data. When a logarithmic axis carries no numbers but shows the standard minor ticks at $\log_{10} 2, \dots, \log_{10} 9$, the decade length is inferred from the tick pattern, so ratios along that axis are recoverable. The method recovers a synthetic figure with known ground truth, and on OpenAI's o1 launch chart [@openai2024o1] the highest digitized point agrees with the score stated in the post's text.

# The atlas

<!-- BEGIN atlas:atlas-counts -->
| Quantity | Count |
|---|---|
| Sources | 135 |
| Featured sources (full explorers) | 59 |
| Laws and measurements | 300 |
| Fitted constants and reported statistics | 1184 |
| Verbatim quotes | 226 |
| Functional forms (sympy) | 32 |
| Checked items with a passing verdict | 1646 / 1646 |
| of which found in the source text by the matcher (quotes verbatim or near; values written in the text) | 1516 |
| of which found by the matcher but weak (a common number with no describing words nearby) | 106 |
| of which checked by hand only (value in an equation image or figure) | 24 |
<!-- END atlas:atlas-counts -->

<!-- BEGIN atlas:chapter-counts -->
| Chapter | Sources | Featured | Laws |
|---|---|---|---|
| Pretraining | 19 | 10 | 62 |
| Architecture & efficiency | 10 | 8 | 29 |
| Test-time compute | 23 | 9 | 44 |
| RL compute | 15 | 5 | 44 |
| Agents & swarms | 20 | 8 | 38 |
| Other modalities & domains | 14 | 8 | 49 |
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

We refitted the doubling time of the 50% time horizon from METR's released data file by ordinary least squares on the logarithm of the horizon against release date, using METR's filters (state-of-the-art models, horizons up to sixteen hours). As in METR's code, the state-of-the-art flag is recomputed inside each window. We bootstrapped over models with a fixed seed. Because this re-runs the same computation on METR's own per-model estimates, it is a computational reproduction, not an independent measurement; and because METR's interval is wide, the pass criterion has little power. A1e and the window comparison below were added after seeing the data.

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

The first version of this comparison concluded that the windows were indistinguishable. Our audit found that conclusion to be an artifact of the degenerate bootstrap. Chow's predictive-failure test [@chow1960] instead shows that the March 2023 GPT-4 point is far above the 2024-onward line, even allowing for METR's own measurement error. With only two early models, it cannot tell a change of slope from one atypical model.

<!-- BEGIN atlas:a1-verdict -->
**Reproduced (computational).** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.
<!-- END atlas:a1-verdict -->

![METR's time horizons with the atlas's refit of the doubling time for the main window; dashed beyond the last fitted model.](figures/time-horizons.svg){width=90%}

## A2: Epoch AI's compute growth

We refitted the growth rate of training compute of notable models from Epoch AI's released CSV, restricted to models published before Epoch's 2024 analysis (A2a, pre-registered). A2b, A2c and A2d were added after seeing the data. A2e follows Epoch's analysis notebook for its frontier definition (models in the running top ten by training compute, ranked against every earlier model, same-date models ranked together, two AlphaGo outliers dropped) and is compared with Epoch's published frontier estimate. A2d ranks only models from 2010 on and is a sensitivity check. A2c uses the CSV's current frontier flag, which marks the running top five, a different selection.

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

## A3: Consistency of published constants

<!-- BEGIN atlas:a3-findings -->
| Check | Computed (printed values) | Range over the rounding of the inputs | Stated in the source | Verdict |
|---|---|---|---|---|
| Chinchilla a = β/(α+β), printed (rounded) constants | 0.4516 | 0.4435–0.4597 | Table 2: 0.46 (its own interval 0.454–0.455 excludes this point estimate) | consistent within rounding |
| Chinchilla a = β/(α+β), unrounded constants | 0.4565 | 0.4564–0.4566 | Besiroglu et al.'s Table 1, next to these constants: 0.454 | **mismatch beyond rounding** (known) |
| Replication a = β/(α+β) | 0.5126 |  | printed: 0.5126 | consistent |
| Tokens per parameter at Gopher's budget: printed constants | 92.6 | 43.8–196.0 | replication paper: approximately 70 (budget not stated) | consistent within rounding |
| Tokens per parameter at Gopher's budget: unrounded constants | 59.1 |  | replication paper: approximately 70; these constants reach it at 4e+24 FLOPs | lower at this budget; budget not stated |
| Tokens per parameter at Gopher's budget: replication fit | 18.4 |  | replication paper: around 20 | consistent (curator tolerance) |
| ScaleRL asymptote spread across fit windows | 0.010 |  | stated margin ±0.02 | consistent |
| o1 highest digitized test-time point (%) | 74.88 |  | text: 74.0 | consistent (reading error) |
| Llama 3 tokens at the flagship budget from the printed (α, A) | 1.05e+13 | 7.61e+12–1.44e+13 | stated extrapolation: 1.655e+13 | **mismatch beyond rounding** |
| Chinchilla Table 3, C / 6ND for the 400M row | 1.000 | 0.834–1.222 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 1B row | 0.998 | 0.661–2.010 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 10B row | 1.000 | 0.663–2.008 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 67B row | 0.955 | 0.917–0.996 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | below the range at printed values, inside within rounding |
| Chinchilla Table 3, C / 6ND for the 175B row | 0.991 | 0.974–1.009 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 280B row | 0.999 | 0.968–1.031 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 520B row | 0.999 | 0.945–1.059 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 1T row | 0.998 | 0.661–2.009 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 10T row | 1.002 | 0.642–2.082 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, Gopher row at the paper's own FLOP count (App. F) / 6ND | 1.045 |  | Table A4: 0.99–1.1 | inside |
| DeepSeek LLM: product of the allocation prefactors (M_opt D_opt = C) | 1.0001 | 0.99982–1.00042 | Eq. 4 implies 1 | consistent within rounding |
| DeepSeek LLM: sum of the allocation exponents | 1.0000 | 0.99990–1.00010 | Eq. 4 implies 1 | consistent within rounding |
| Jones: test-compute cut per tenfold training, from the Fig. 9 slope | 15.8 | 14.1–17.8 | text: about 15 | consistent within rounding |

| Chinchilla-form fit | largest N fitted | largest D fitted | form value there | floor E | drawn as | verdict as drawn | verdict if read as a loss |
|---|---|---|---|---|---|---|---|
| aghajanyan2023/image-text | 6.7e+09 | 1e+11 | 64.28 | 2.47 | perplexity | plausible | implausible: above a uniform guess over 2^20 tokens even in bits |
| aghajanyan2023/image | 6.7e+09 | 1e+11 | 53.36 | 2.84 | perplexity | plausible | implausible: above a uniform guess over 2^20 tokens even in bits |
| aghajanyan2023/text | 6.7e+09 | 1e+11 | 18.37 | 2.42 | perplexity | plausible | plausible |
| aghajanyan2023/speech | 6.7e+09 | 1e+11 | 3.63 | 3.02 | perplexity | plausible | plausible |
| aghajanyan2023/speech-text | 6.7e+09 | 1e+11 | 3.36 | 2.69 | perplexity | plausible | plausible |
| krajewski2024/dense | 8.5e+07 | 6.6e+10 | 3.23 | 0.47 | loss | plausible | plausible |
| aghajanyan2023/molecules | 6.7e+09 | 1e+11 | 2.69 | 2.39 | perplexity | plausible | plausible |
| sardana2023/fit-le500 | 6e+09 | 1.23e+12 | 2.28 | 0.95 | loss | plausible | plausible |
| sardana2023/fit-le250 | 6e+09 | 6.15e+11 | 2.26 | 0.98 | loss | plausible | plausible |
| sardana2023/fit-le100 | 6e+09 | 2.46e+11 | 2.22 | 0.17 | loss | plausible | plausible |
| sardana2023/fit-all | 6e+09 | 1.51e+12 | 2.20 | 1.45 | loss | plausible | plausible |
| besiroglu2024/replication-fit | 1.6e+10 | 5e+11 | 2.06 | 1.8172 | loss | plausible | plausible |
| hoffmann2022/parametric-loss | 1.6e+10 | 5e+11 | 2.05 | 1.69 | loss | plausible | plausible |
| besiroglu2024/hoffmann-unrounded | 1.6e+10 | 5e+11 | 2.02 | 1.6934 | loss | plausible | plausible |
| cuervo2024/speech | 8.23e+08 | 8.5e+09 | 1.98 | 1.73 | loss | plausible | plausible |
| cuervo2024/speech-unigram | 3.09e+08 | 6.31e+09 | 1.87 | 1.42 | loss | plausible | plausible |
| aghajanyan2023/code | 6.7e+09 | 1e+11 | 1.66 | 0.16 | perplexity | plausible at the corner, but its floor E is a perplexity below one (impossible) | plausible |
<!-- END atlas:a3-findings -->

These checks recompute derived quantities from the extracted constants and compare them with what each source states:

Each comparison is made between rounding intervals. The computed quantity is evaluated at every corner of the box of values that round to the printed inputs, and a mismatch is reported only if its range does not overlap the stated value's own rounding interval, as the protocol requires.

- **Known issues, reproduced.** Hoffmann et al.'s Table 2 prints an Approach 3 point estimate outside its own interval, and the unrounded constants give an exponent that does not match the one printed next to them [@besiroglu2024].
  - @besiroglu2024 state that Hoffmann et al.'s parameters suggest about seventy tokens per parameter, without giving the budget.
  - At Gopher's budget, that value lies inside the wide range the rounded constants allow. The unrounded constants reach it only at a larger budget, because the ratio grows with compute.
- **Table 3: not a mismatch.** In the direction of the paper's Table A4 (its FLOP count over $6ND$), the Gopher-sized row lies below the stated range at its printed values.
  - Within the rounding of its two-digit token count, it reaches the range.
  - At the paper's own FLOP count of that run (App. F), it lies inside.
- **Pre-registered checks.** DeepSeek's allocation constants multiply back to the budget [@deepseek2024llm], and Jones' fitted slope reproduces the stated trade-off [@jones2021]. Both were implemented only after review.
- **Llama 3: a mismatch beyond rounding.** Its printed allocation constants give fewer tokens at the flagship budget than the paper's own extrapolation [@llama3-2024], even at the most favourable corner of their rounding. So rounding cannot explain the gap, contrary to our first interpretation.
- **Aghajanyan et al.: inconsistent under either reading (post hoc).**
  - Read as losses, two of their printed uni-modal fits [@aghajanyan2023], image and image-text, would predict at their largest fitted sizes a loss above that of a uniform guess over a ceiling vocabulary, even in bits. That is implausible for trained models.
  - Their Eq. 3, as printed, fits the log-sum-exp of the three terms to the loss itself rather than to its logarithm, which would make the constants describe perplexity. Read that way, the fits are plausible at their largest sizes, but the code fit's floor is a perplexity below one, which no model can reach.
  - The atlas draws the fits as perplexity, labelled as its own reading.
  - A first version of this check, which compared the reducible term with the floor, also flagged plausible fits and was replaced.

Where a source gives no precision ("approximately", "around"), the tolerance is the curator's and is stated next to the test. The mismatches are reported on the source pages; the data are not adjusted.

# Disagreements

![Reported doubling times of agent time horizons over time, with the atlas's refits of METR's data for different windows.](figures/horizon-doublings.svg){width=90%}

The atlas records disputes as links between sources:

- Kaplan vs Chinchilla, and the reconciliations [@porian2024; @pearce2024]
- Chinchilla's Approach 3 vs its replication [@besiroglu2024]
- emergent abilities vs metric artefacts [@wei2022; @schaeffer2023]
- RL vs base models at large $k$ [@yue2025rlvr; @liu2025prorl]
- debate vs voting [@du2023debate; @choi2025debatevote]
- routed vs fine-grained experts [@clark2022; @krajewski2024]

METR's own estimate of the doubling time of agent time horizons has shortened across task suites and updates [@kwa2025metr; @metr2026th11; @metr2026q4]. Our refits give a shorter doubling time from 2024 than from 2023. A predictive-failure test shows that the March 2023 GPT-4 point does not lie on the 2024-onward trend, consistent with a faster recent trend, though two early models cannot separate a change of slope from one atypical model.

# Related work

Epoch AI's trend dashboards and its 2023 literature review [@villalobos2023], METR's time-horizon page [@metr2026timehorizons], surveys of scaling-law practice [@li2025misfitting; @sengupta2025upscale] and the Stanford AI Index [@aiindex2026] each cover part of this space. The atlas differs in combining four things: many laws redrawn interactively from their constants; test-time, RL and agent scaling alongside pretraining; per-item provenance with automated verification; and reproductions from released data.

# Discussion and limitations

The atlas verifies that quotes and numbers appear in their sources, not that they were attached to the right meaning (symbol, unit, axis, sign), and the negative control shows that a found number is weak evidence of the exact digits. Two reviews read sources for meaning. The first, review 1, read a sample reported as random:

<!-- BEGIN atlas:review-rate -->
| Sampled sources | Count | Share | 95% Wilson CI |
|---|---|---|---|
| At least one critical or major error in the data file | 5/34 | 15% | 6%–30% |
| At least one finding of any severity | 26/34 | 76% | 60%–88% |

Review 1 reports a seeded random sample of 34 of 135 sources, read against their text for meaning (reports/reviews/review-1.md). It did not record the sampled ids; they were reconstructed afterwards from its findings and its list of sources found correct, so the randomness of the sample cannot be verified. The rate describes the data before the fixes and re-checks that followed.
<!-- END atlas:review-rate -->

Its errors were fixed and, as the protocol requires, every curation batch was then re-checked in full against its sources (`reports/reviews/`). The second was an independent audit, run with a pre-registered severity rubric. It did not read the earlier reviews and re-checked every source and every analysis, so its count is a census of all sources by an AI auditor and a lower bound on the true error count:

<!-- BEGIN atlas:audit2-rate -->
| Audit 2 (census of all sources) | Count | Share |
|---|---|---|
| Sources with at least one critical or major finding in their data file | 14/135 | 10% |
| Sources with at least one finding of any severity | 75/135 | 56% |
| Critical value or meaning errors in items that had a passing verification verdict | 0 |  |

All 257 findings by severity: critical 2, major 38, minor 180, nit 37. By status: fixed 233, no-change-needed 16, not-fixed 8. A census by an AI auditor, so a lower bound on the true number of errors (protocol: reports/reviews/audit-2/protocol.md).
<!-- END atlas:audit2-rate -->

The audit found no wrong constant value. Its critical findings concerned a review's description of a source and a degenerate statistical test (A1). Its major findings concerned setup fields, fitted ranges, prose that overclaimed, and the analyses (A2's frontier selection, A3's missing rounding intervals). All were fixed or resolved, and are listed in `reports/reviews/audit-2/`. Several further limitations remain:

- **Vendor reports.** Much of the evidence on test-time and agent scaling is reported by developers about their own systems, often only as figures, and is flagged as such.
- **Post-cutoff sources.** Sources published after June 2026 were verified only by fetching them.
- **Incommensurable exponents.** Exponents from different setups are not pooled, because data, tokenizers, parameter definitions and losses differ.
- **Selection.** Inclusion depends on the seed search. The candidate list was already screened by the survey agents when it was committed, and their queries were not logged, so the flow counts start from that list rather than from the records identified. Non-English and unpublished industrial results are under-represented.
- **Common numbers.** Small whole numbers and short decimals remain weaker evidence even with the context check, which looks for describing words near any occurrence rather than in the located table or section.
- **Deviations from the protocol.** The per-batch spot-check was replaced by a later global review and full re-checks; A1's release vs. evaluation date variant could not be run; several A1 and A2 variants and A3 checks were added after seeing the data; the candidate fact-check was folded into verification; the literature reviews were written after curation; and items dropped during curation were recorded only after review, partly reconstructed. All are listed in the preregistration's addendum.

# Conclusion

An atlas that treats every number as data with provenance makes scaling laws easier to compare, harder to misquote and possible to check. Two widely cited trends were reproduced computationally from released data. The consistency checks, compared within rounding, reproduced known issues and found two inconsistencies inside published sources: Llama 3's allocation constants and Aghajanyan et al.'s fits. They are reported rather than corrected. A third apparent mismatch disappeared once rounding was respected. Text matching alone did not catch errors of meaning and is weak evidence of exact digits; reviews did catch such errors, including errors in our own analyses. This argues for pairing automated verification with independent human or model review. The atlas, its dataset and its code are public, and every number in this paper was generated by the pipeline from those files.

# Availability

- Website: <https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/>
- Code and data: <https://github.com/BurnyCoder/atlas-of-scaling-laws-in-ai>
- Dataset: <https://huggingface.co/datasets/BurnyCoder/atlas-of-scaling-laws-in-ai>

# AI statement

Claude Code (Anthropic) wrote this codebase and paper, following an exact specification provided by the human author, who directed the work. Human cleanup and rewriting are in progress.

# References
