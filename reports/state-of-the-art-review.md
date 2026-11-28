# State-of-the-art review: existing atlases, tools and methods

**Author:** Libor "Burny" Burian · **Date:** 2026-11-28

This review surveys what already exists for collecting, visualizing and fitting scaling laws, and positions the atlas relative to it.

## Existing collections and trackers
| Resource | What it covers | Interactive | Provenance per number | Covers test-time, RL, agents |
|---|---|---|---|---|
| [Epoch AI Trends](https://epoch.ai/trends) and [data hub](https://epoch.ai/data/ai-models) | Macro trends (compute, cost, hardware, capabilities), CC BY data | Yes (trend charts) | Per model in the data hub (link, reference and estimate notes for each entry); dataset-level on trend pages | Partly (capabilities index) |
| [Epoch AI scaling-laws literature review (2023)](https://epoch.ai/publications/scaling-laws-literature-review) | Database of scaling laws for different tasks and architectures, with reviews of dozens of papers (January 2023) | No | Per paper | No (predates them) |
| [METR time horizons](https://metr.org/time-horizons/) | Task-length horizons of frontier agents, CC BY data | Yes | Per model | Agents only |
| [Our World in Data: AI](https://ourworldindata.org/artificial-intelligence) | Macro charts built on Epoch AI, AI Index and other data | Yes | Dataset-level | No |
| [Stanford AI Index](https://hai.stanford.edu/ai-index/2026-ai-index-report) | Annual report (CC BY-ND) | No | Per chart | Partly |
| [Awesome-ScalingLaws](https://github.com/RZFan525/Awesome-ScalingLaws) | Paper list, no commits since April 2023 | No | No | No |
| [(Mis)Fitting survey](https://arxiv.org/abs/2502.18969), [Sengupta et al. survey](https://arxiv.org/abs/2502.12051) | Surveys of scaling-law papers and fitting practice | No | Per paper | Partly |

**Gap.** No existing resource does all of the following:
- redraws many scaling laws interactively from their published constants;
- covers test-time, RL and agent scaling alongside pretraining;
- attaches a verified quote and an exact location to each number;
- draws a curve solid only inside the fitted range the source states, dashed beyond it and dotted where no range is stated;
- reproduces headline trends from released data.

This atlas does those things. It reuses the existing collections rather than duplicating them:
- Epoch AI and METR data are used directly, under CC BY 4.0.
- Epoch's 2023 review, the surveys and the awesome list served as seeds for the candidate list.

## State of the art in fitting scaling laws
- **Parametric loss fits.** Hoffmann et al. fit E + A/N^α + B/D^β with a Huber loss on log-loss and L-BFGS from a grid of initialisations ([Chinchilla](https://arxiv.org/abs/2203.15556)). Running the optimizer to convergence and bootstrapping for uncertainty matters ([Besiroglu et al.](https://arxiv.org/abs/2404.10102)).
- **Experimental-design pitfalls.** These include counting parameters with or without embeddings ([Pearce & Song](https://arxiv.org/abs/2406.12907)), and last-layer FLOPs, warmup duration and scale-dependent optimizer tuning ([Porian et al.](https://arxiv.org/abs/2406.19146)). Porian et al. also show that learning-rate decay is not essential for the Chinchilla allocation to emerge. Which runs to include, and how to extrapolate from cheap fits, is covered by [Choshen et al.](https://arxiv.org/abs/2410.11840). A reporting checklist comes from [Li et al.](https://arxiv.org/abs/2502.18969).
- **Beyond power laws:**
  - smoothly broken power laws ([Caballero et al.](https://arxiv.org/abs/2210.14891));
  - sigmoids for saturating RL ([ScaleRL](https://arxiv.org/abs/2510.13786));
  - exponentiated power laws for coverage ([Brown et al.](https://arxiv.org/abs/2407.21787)), explained by heavy-tailed success distributions ([Schaeffer et al. 2025](https://arxiv.org/abs/2502.17578)).
- **Downstream prediction:**
  - two-step loss-to-accuracy fits ([Llama 3](https://arxiv.org/abs/2407.21783), [Bhagia et al.](https://arxiv.org/abs/2412.04403));
  - observational laws across model families ([Ruan et al.](https://arxiv.org/abs/2405.10938));
  - with cautions about reliability ([Lourie et al.](https://arxiv.org/abs/2507.00885)).

## State of the art in reporting and reproducibility (used here)
- **Systematic review reporting:** [PRISMA 2020](https://www.prisma-statement.org/) ([Page et al. 2021](https://doi.org/10.1136/bmj.n71)). The atlas borrows two of its elements: it pre-registers its protocol and reports the flow from candidates to inclusion. It is not a PRISMA systematic review: candidates came from web surveys rather than a documented database search, and no screened-out records are reported.
- **Digitizing figures.** Tools such as [WebPlotDigitizer](https://automeris.io/) are standard practice. The atlas replaces manual clicking with scripted, calibration-file digitization, including inference of unnumbered log axes from the minor-tick pattern, so readings are reproducible.
- **Symbolic single source of truth.** [SymPy](https://www.sympy.org/) ([Meurer et al. 2017](https://doi.org/10.7717/peerj-cs.103)) generates both LaTeX and code from one expression, so displayed and evaluated equations cannot diverge.
- **Visualization practice:** a colorblind-validated categorical palette, no dual axes, and table views for accessibility, following the dataviz guidance used by the project.

## Position of this atlas
The atlas is a meta-research resource, not a new scaling law. Its contributions:
1. A source-checked, provenance-annotated database of scaling laws across eight areas (automated checks confirm that each quote and value appears in its source, not that it means what the atlas says).
2. Interactive explorers that make fitted ranges and extrapolation visible.
3. Reproductions of two widely cited trend estimates from released data.
4. Consistency checks that surface inconsistencies inside published sources.
