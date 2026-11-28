# Atlas of Scaling Laws in AI

**An interactive, fully sourced atlas of the scaling laws reported across AI.** It covers pretraining, architecture and efficiency, test-time compute, RL compute, agents and agent swarms, other modalities and scientific domains, macro trends, and the critiques and failure modes of all of these. Every chart is redrawn from the equations, tables and datasets the authors published. Every quote and constant is checked against its source text, by a script where it can read the value and by hand otherwise, and an independent audit re-read every source for meaning. Every curve is solid only where the source states the data it was fitted on (dashed beyond, dotted where no range is stated).

**Live site:** https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/
- [Overview: all the key laws on one page](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/#/overview)
- [Atlas map](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/#/)
- [Tools](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/#/tools)
- [Where sources disagree](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/#/disagreements)

**Dataset:** [huggingface.co/datasets/BurnyCoder/atlas-of-scaling-laws-in-ai](https://huggingface.co/datasets/BurnyCoder/atlas-of-scaling-laws-in-ai) · **Collection:** [Atlas of Scaling Laws in AI](https://huggingface.co/collections/BurnyCoder/atlas-of-scaling-laws-in-ai-6b0ab50573427605f5b09b85) · **Paper:** [reports/paper.pdf](reports/paper.pdf)

![The atlas map: every source by publication date and chapter](docs/images/atlas-map.png)

## In plain language
A *scaling law* says how much better an AI system gets when it gets more of something: a bigger model, more data, more training compute, more time to think when answering, more reinforcement-learning practice, or more cooperating agents. Many of these look like straight lines on log-log charts (power laws). Others level off, bend, break, or even reverse.

This project collects them in one place. For each one it shows:
- the chart, redrawn from the authors' own numbers;
- a short quote from the source;
- a link to the exact equation, table or figure;
- what the law means, and where it stops being trustworthy.

## In expert terms
The atlas is a curated database, checked by machine against the source texts: one YAML file per source. Each file records:
- the functional form;
- constants with locators and reported uncertainty;
- the fitted range and setup: metric and unit, eval set, parameter definition, FLOP convention, reducible or total loss;
- data points with explicit provenance (`equation`, `table`, `text`, `dataset`, `digitized`, `schematic`);
- short verbatim quotes;
- caveats and disputes linked to other sources.

A Python pipeline does the following.
- **Validates** everything against a pydantic schema and a pre-registered curation policy.
- **Generates code from one definition per form.** Each functional form is written once in sympy, which yields both the displayed LaTeX and the evaluated TypeScript.
- **Verifies every source.** It fetches the pinned arXiv version, or the page through a browser and Wayback fallback chain. Every quote must match verbatim (near-verbatim only if all digits match), every constant must appear in the text, and arXiv metadata must agree with arXiv. Values the script cannot read (in equation images or figures) are checked by hand and marked as such. Verdicts are committed and checked offline in CI.
  - This establishes that a value is written somewhere in the source, not at its cited location, and not that it means what the atlas says (symbol, unit, axis, sign).
  - A negative control shows how weak that evidence is on its own: a constant shifted by one unit in its last digit is often also "found" ([methodology](#methodology)).
  - Meaning was checked by two reviews: a sampled review, then an independent audit of every source.
- **Reproduces published trends** from released data (METR, Epoch AI).
- **Runs consistency checks** that recompute each source's own derived claims from the extracted constants.

## Highlights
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

**Reproductions** (pre-registered in [reports/preregistration.md](reports/preregistration.md); CPU only):

- **A1: METR time-horizon doubling time.** Refitted from METR's CC BY data file, it matches METR's stored estimate; the full table is in [the A1 report](reports/experiments/a1-metr-reproduction/experiment.md). Post hoc, the GPT-4 model of March 2023 lies far above the 2024-onward trend extrapolated back (Chow predictive-failure test), so the faster recent trend does not reach back to early 2023. An earlier claim that the two windows are indistinguishable came from a degenerate bootstrap and was withdrawn by the audit.
<!-- BEGIN atlas:a1-verdict -->
**Reproduced (computational).** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.
<!-- END atlas:a1-verdict -->
- **A2: Epoch AI training-compute growth.** Refitted from Epoch's CC BY CSV: [the A2 report](reports/experiments/a2-epoch-reproduction/experiment.md). A post hoc check of Epoch's separate frontier estimate is fragile: following Epoch's own selection procedure it lands just below the published interval, and with a looser ranking just inside.
<!-- BEGIN atlas:a2-verdict -->
**Reproduced.** Refit ×3.79/year vs published ×4.1/year (90% CI 3.7–4.6). Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.
<!-- END atlas:a2-verdict -->
- **A3: Consistency checks** ([report](reports/experiments/a3-consistency/experiment.md)). Each check recomputes a quantity the source states from the constants the atlas extracted. Mismatches are reported, not corrected:
  Since the audit, every check compares the rounding intervals of the printed values, as the protocol requires.
  - **Chinchilla's Approach 3 exponent: known.** Hoffmann et al.'s Table 2 prints a point estimate outside its own interval. [Besiroglu et al.](https://arxiv.org/abs/2404.10102) discuss this and the effect of rounding on tokens per parameter. The atlas reproduces their qualitative point, but their "approximately 70" cannot be tied to a budget: it lies inside the wide range the rounded constants allow at Gopher's budget, while the unrounded constants reach it only at a larger budget.
  - **Chinchilla's Table 3: not a mismatch.** The Gopher-sized row lies below Table A4's C/6ND range at its printed values, but reaches it within the rounding of its two-digit token count. At the paper's own FLOP count of that run (App. F), it lies inside.
  - **DeepSeek LLM and Jones: pass.** DeepSeek's allocation constants multiply back to the compute budget, and Jones's fitted slope reproduces the trade-off stated in the text (both pre-registered).
  - **Llama 3: a mismatch beyond rounding.** Its printed allocation constants give fewer training tokens at the flagship budget than the paper's own extrapolation, even at the most favourable rounding.
  - **Aghajanyan et al.: inconsistent under either reading.** Their Eq. 3, as printed, fits the log-sum-exp of the three terms to the loss itself, not to its logarithm as in Chinchilla, which would make the printed constants describe perplexity. Read as losses, the image and image-text fits would exceed a uniform guess over the atlas's ceiling vocabulary at their largest fitted sizes. Read as perplexities, they are plausible there, but the code fit's floor is a perplexity below one, which no model can reach. The atlas draws the fits as perplexity, labelled as its own reading.
- **Unlabelled axes.** OpenAI's o1 chart has log axes without numbers. Assuming standard base-ten minor ticks, its tick pattern implies the plotted points span somewhat less than two orders of magnitude. A reading of about 100× per panel, used for example by [Ord](https://www.tobyord.com/writing/how-well-does-rl-scale), would then overstate the span. Under the tick reading the two panels span different ranges, so the ratio of their slopes also depends on which reading is used.

![METR time horizons with the atlas's refit (A1)](docs/images/time-horizons.png)

**What is new here.** Several resources already exist:
- Epoch AI's [Trends](https://epoch.ai/trends) and [2023 literature review](https://epoch.ai/blog/scaling-laws-literature-review)
- METR's [time-horizon page](https://metr.org/time-horizons/)
- [Awesome-ScalingLaws](https://github.com/RZFan525/Awesome-ScalingLaws)
- the [(Mis)Fitting survey](https://arxiv.org/abs/2502.18969)

Each covers a slice. This atlas combines, in one place:
- many laws, redrawn interactively from their constants;
- test-time, RL and agent scaling alongside pretraining;
- per-item provenance and verification, plus reproducible digitization of figure-only results;
- explicit display of fitted ranges and disputes.

See [reports/state-of-the-art-review.md](reports/state-of-the-art-review.md).

## What you can do on the site
- **Overview:** the most important laws as about 60 interactive tiles, with chapter filters, search, sliders, equations, key constants and explanations.
- **Atlas map:** every source by date in eight colored chapter lanes; click a marker to open it.
- **Source pages and law explorers:** each has
  - the curve (solid inside the fitted range the source states, dashed outside, dotted where no range is stated) with sliders that warn when you extrapolate;
  - points marked by provenance, with error bars;
  - the KaTeX equation, generated from the same sympy expression that draws the curve;
  - constants with deep links and badges saying whether each value was found in the source text;
  - setup and units, a data table with CSV download, caveats, disputes and BibTeX.
- **Tools:**
  - compute-optimal allocation across published loss fits;
  - agent time horizons with refits (A1);
  - training compute over time (A2);
  - the exponent atlas, as small multiples that are never pooled;
  - RL curves: ceiling vs efficiency.
- **Disagreements, sources and methodology:** the time-horizon doubling estimates over time and source-to-source disputes; a searchable sources table with BibTeX and CSV export; and a methodology page with verification statistics.
- **Static pages:** a crawlable page per source with citation metadata (`/s/<id>/`).

![ScaleRL: saturating RL compute curves](docs/images/scalerl-overlay.png)

## Gallery
These are the site's own charts, exported by `uv run atlas figures`.

| | |
|---|---|
| ![From Kaplan to Chinchilla, one correction at a time](docs/images/porian-steps.png) | ![Compute-optimal tokens per parameter by fit](docs/images/compute-optimal.png) |
| From Kaplan to Chinchilla: the allocation exponent after each correction ([Porian et al.](https://arxiv.org/abs/2406.19146)) | Compute-optimal tokens per parameter implied by each Chinchilla-form fit |
| ![Agent time-horizon doubling estimates over time](docs/images/horizon-doublings.png) | ![o1 test-time scaling, digitized](docs/images/o1-test-time.png) |
| Reported doubling times of agent time horizons, with the atlas's refits | o1's test-time scaling, digitized from an unnumbered log axis |
| ![Training compute of notable models](docs/images/compute-trends.png) | ![RL curves: ceiling vs efficiency](docs/images/rl-map.png) |
| Training compute of notable models with the A2 refit (Epoch AI data) | RL compute curves by asymptote and midpoint ([ScaleRL](https://arxiv.org/abs/2510.13786)) |

## Contents by chapter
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

The full list of sources is in [docs/sources.md](docs/sources.md) (generated).

## How it works
```mermaid
flowchart LR
  Y["data/sources/*.yaml"] --> L["load + validate"]
  F["data/forms.yaml (sympy)"] --> G["codegen: TS + LaTeX"]
  L --> V["verify against sources"] --> R["results/verification.json"]
  X["data/external (Epoch, METR)"] --> D["derive: A1, A2, A3"]
  L --> E["export atlas.json"]
  R --> E
  D --> E
  G --> W["website (Vite + Plotly)"]
  E --> W --> P["figures, paper, HF dataset"]
```

When you run the project:
1. `atlas build` validates every source file against the schema and the policy (quote limits, no hand-typed numbers in prose, valid cross-references, constants that match their form). It generates the TypeScript evaluators and types, then writes `web/public/data/atlas.json`, the derived results and the static pages.
2. `atlas verify` downloads each source (cached, with arXiv throttled across processes) and records a verdict for every quote, constant and tabulated value.
3. `atlas derive` runs the reproductions.
4. `npm --prefix web run build` builds the static site that GitHub Pages serves.

See [docs/architecture.md](docs/architecture.md) for the module map, and [docs/adding-a-source.md](docs/adding-a-source.md) for the curation procedure.

## Methodology
- **Protocol:** [reports/preregistration.md](reports/preregistration.md) fixes the inclusion rules, extraction fields, verification thresholds and analyses A1–A4, committed before any extraction ([PRISMA 2020](https://www.prisma-statement.org/) in spirit).
- **Candidates:** [data/candidates.csv](data/candidates.csv), from three independent web surveys. The flow from candidates to included sources is in [reports/literature-review.md](reports/literature-review.md).
- **Provenance and quote policy:**
  - Quotes are short and attributed. Sources that are not openly licensed get 1 quote of 15 words or fewer; CC BY sources get up to 3 quotes of 40 words or fewer.
  - Figures are never copied; every chart is redrawn from numbers.
  - Digitized points come from committed calibration files and carry reading-error bars.
- **Verification statuses:**
<!-- BEGIN atlas:verification-statuses -->
| Verdict | Items |
|---|---|
| found | 1290 |
| manual | 24 |
| verbatim | 226 |
| weak | 106 |
<!-- END atlas:verification-statuses -->
- **Review of meaning.** Two reviews read sources against their text for meaning. The first, review 1, read a sample:

<!-- BEGIN atlas:review-rate -->
| Sampled sources | Count | Share | 95% Wilson CI |
|---|---|---|---|
| At least one critical or major error in the data file | 5/34 | 15% | 6%–30% |
| At least one finding of any severity | 26/34 | 76% | 60%–88% |

Review 1 reports a seeded random sample of 34 of 135 sources, read against their text for meaning (reports/reviews/review-1.md). It did not record the sampled ids; they were reconstructed afterwards from its findings and its list of sources found correct, so the randomness of the sample cannot be verified. The rate describes the data before the fixes and re-checks that followed.
<!-- END atlas:review-rate -->

  The errors it found were fixed, and every curation batch was then re-checked in full ([reports/reviews/](reports/reviews/)).

  The second, audit 2, was independent: it did not read the earlier reviews, used a pre-registered severity rubric ([protocol](reports/reviews/audit-2/protocol.md)), and re-checked every source, so its count is a census rather than a sample estimate. Its findings were fixed or resolved ([audit report](reports/reviews/audit-2/audit-2.md)).

<!-- BEGIN atlas:audit2-rate -->
| Audit 2 (census of all sources) | Count | Share |
|---|---|---|
| Sources with at least one critical or major finding in their data file | 14/135 | 10% |
| Sources with at least one finding of any severity | 75/135 | 56% |
| Critical value or meaning errors in items that had a passing verification verdict | 0 |  |

All 257 findings by severity: critical 2, major 38, minor 180, nit 37. By status: fixed 233, no-change-needed 16, not-fixed 8. A census by an AI auditor, so a lower bound on the true number of errors (protocol: reports/reviews/audit-2/protocol.md).
<!-- END atlas:audit2-rate -->

- **What a verification verdict is worth.** A negative control shifts every constant found by the script by one unit in its last digit and runs the same matcher (post hoc, audit 2):

<!-- BEGIN atlas:verification-control -->
| Constants | Perturbed values also found | Share | Items with at least one perturbed value found |
|---|---|---|---|
| All constants found by the matcher | 742 / 2326 | 32% | 41% |
| Common numbers (small whole numbers, short decimals) | 551 / 1000 | 55% | 67% |
| Other numbers | 191 / 1326 | 14% | 22% |

Post hoc (audit 2): each constant with a found or weak verdict was shifted by one unit in its last stored digit, both ways, and the same matcher was run on the same cached text. The share estimates how often a one-digit transcription error would still pass verification.
<!-- END atlas:verification-control -->

  So "found" rules out gross transcription errors and invented numbers, but it often cannot tell a one-digit slip from the right value, especially for small whole numbers and short decimals. Meaning and exact digits rest on the reviews.
- **Deviations from the protocol** are listed in the [preregistration's addendum](reports/preregistration.md#addendum-2026-11-28-deviations-from-this-protocol). In short:
  - The per-batch spot-check was replaced by a later global review and full re-checks.
  - Several A1/A2 variants and A3 checks were added after seeing the data and are labelled post hoc.
  - Dropped items were recorded only after review ([data/screening.yaml](data/screening.yaml)).
  - Audit 2 replaced the degenerate A1 window test, aligned A2's frontier selection with Epoch's notebook, made A3 compare rounding intervals and added the matcher's negative control (D9–D14).
  - The candidate list was already screened by the survey agents when it was committed; the search queries and the screening before it were not logged.
- **Reproducibility.** The external datasets are committed byte-for-byte with sha256 ([data/external/README.md](data/external/README.md)), bootstraps are seeded, and one command regenerates every number in this README (`uv run atlas report`).

## Install and use
Requirements: [uv](https://docs.astral.sh/uv/), Node.js 24+, and, optionally, Google Chrome (smoke test, figure export) and pandoc + typst (paper).

```powershell
git clone https://github.com/BurnyCoder/atlas-of-scaling-laws-in-ai
cd atlas-of-scaling-laws-in-ai
uv sync
npm --prefix web ci
uv run atlas build --strict      # validate, generate code, export the site data
npm --prefix web run dev         # open http://localhost:5173
```

| Command | What it does |
|---|---|
| `uv run atlas build [--strict]` | Validate data, generate forms and types, export `atlas.json`, results and static pages |
| `uv run atlas verify [--source id ...] [--no-save]` | Fetch sources and verify quotes, constants and metadata (network) |
| `uv run atlas grep <arxiv-id or url> "<regex>"` | Show the normalized source text around matches (for curation) |
| `uv run atlas meta <arxiv-id>` | Print arXiv metadata (title, authors, v1 date, version, license) |
| `uv run atlas digitize digitize/<id>/<fig>.yaml` | Re-digitize a figure from its calibration file |
| `uv run atlas derive all` | Run reproductions A1, A2 and the A3 consistency quantities |
| `uv run atlas report` | Regenerate every numeric block in README.md and `reports/` |
| `uv run atlas figures` | Export the site's charts to `docs/images/` and `reports/paper/figures/` |
| `uv run atlas paper` | Build `reports/paper.pdf` (pandoc + typst) |
| `uv run atlas hf-export` | Write the Hugging Face dataset to `build/hf/` |

**Tests:**
- `uv run pytest -m "not site"`: schema, policy, normalization, quote matching, digitizer, forms, consistency, reproductions, verdict freshness.
- `npm --prefix web test`: generated forms against Python golden values, and the curve model.
- `npm --prefix web run build && uv run pytest -m site`: every route rendered in Chrome with zero console errors.

Logs go to `logs/`.

## Technologies
- **Data pipeline:** Python 3.13 with uv, pydantic, sympy, httpx, BeautifulSoup, pypdfium2, rapidfuzz, numpy, scipy, Playwright.
- **Website:** TypeScript with Vite, Plotly.js (cartesian bundle, lazy-loaded) and KaTeX. Colors come from a colorblind-validated 8-slot palette, one slot per chapter, with separate light and dark steps.
- **Delivery:** GitHub Actions (CI and Pages), pandoc and typst for the paper, and the Hugging Face Hub for the dataset.

## Repository layout
```
src/atlas/        pipeline: schema, load, policy, forms (sympy codegen), fetch, verify, digitize, datasets,
                  derive (A1-A3), export, report, figures, paper, hf
data/             candidates.csv, sources/*.yaml, forms.yaml + forms.d/, names.yaml + names.d/,
                  overview.yaml, external/ (CC BY datasets)
digitize/         figure calibration files (images are not committed)
web/              the site (src/views, src/charts, src/tools, src/generated)
tests/            pytest suites (+ web/tests for vitest)
results/          verification verdicts and analysis results
reports/          protocol, plan, progress, literature reviews, experiments, reviews, paper
docs/             architecture, curation guide, generated source list, images
```

## To do
- [ ] Match each constant within the table, equation or section its locator names, rather than anywhere in the document (review M8).
- [ ] Add extractors for Epoch's hardware dataset and digitize the few remaining figure-only central results, such as the reward-model over-optimization coefficients.
- [ ] Add laws as new reports appear, and re-run `atlas verify` periodically, since pages change.
- [ ] Interactive mixed-modal interaction terms (Aghajanyan et al.) and data-mixing laws.
- [ ] Have human experts review the featured entries; audit 2 was a census by an AI auditor, whose recall is below one.
- [ ] Extract the constants the audit found but did not add: Zhang et al.'s Table 4 fine-tuning laws (needs a new form) and the accuracy-against-output-tokens charts of OpenAI's GPT-5 post.
- [ ] Enforce comparability on overview overlays with a `comparable_with` tag checked by the build, instead of notes (review M14).
- [ ] Mark analytic derivations (such as horizon compounding), which have no fitted range, so they are not drawn in the "range not stated" style.
- [ ] Log search queries and screening decisions for future source additions in `data/screening.yaml` as they happen.

## License and citation
- **Code:** [MIT](LICENSE).
- **Curated data:** [CC BY 4.0](LICENSE-DATA). Quotes remain the copyright of their authors. Epoch AI and METR data are used under CC BY 4.0.
- **Citation:** see [CITATION.cff](CITATION.cff). Please also cite the original source of any law you use; every source page has its BibTeX.
