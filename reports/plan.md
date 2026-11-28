<!-- Copied from the approved implementation plan on 2026-11-28; kept up to date as the work proceeds. -->

# Plan: Atlas of Scaling Laws in AI (interactive, fully sourced website)

## Context
You asked for a website that maps the scaling laws reported across AI in papers, model-release posts, blog posts and tech reports. It covers pretraining, test-time compute, RL compute, agents and agent swarms, and more. Charts should be as interactive, colorful, explained and detailed as possible, with as much as possible quoted and sourced. Constraints: no GPU, no running or training models.

The folder is empty and is not yet a git repository. Installed: git, gh (logged in as BurnyCoder), uv 0.13, Node 24, Python 3.15 (the project will pin 3.13, because wheels for 3.15 may lag), pandoc, typst, the hf CLI, and Chrome.

**Decisions you made:**
1. **Tiered coverage.** About 45–60 featured laws, each with a full interactive explorer, plus a catalog of about 140+ sources, each with a quote, a link and a small chart where data allows.
2. **Figure-only sources get digitized points, clearly flagged.** Unlabelled axes are shown as "shape only", and the original is always linked.
3. **Also ship** a survey-style `paper.pdf` and a Hugging Face dataset, in a collection.

**Gap this fills.** Three survey agents checked about 140 candidate sources. The existing sites each cover one trend: Epoch Trends, METR time horizons, OWID. [Awesome-ScalingLaws](https://github.com/RZFan525/Awesome-ScalingLaws) has had no commits since April 2023, and [Epoch's 2023 review](https://epoch.ai/blog/scaling-laws-literature-review) is a static database of scaling laws. None of these combines many laws, covers test-time, RL and agent scaling, and attaches a quote and provenance to each chart.

**Main risk: hallucinated quotes and numbers.** Every quote, constant and point is therefore stored as data with provenance and checked by machine. A design-review agent red-teamed this plan, and its fixes are folded in.

## Architecture
```
data/candidates.csv          all candidate sources + include/exclude decision + reason (PRISMA-style flow)
data/sources/<id>.yaml       one file per included source (metadata, laws, constants, quotes, points, caveats)
data/forms.yaml              each functional form written ONCE as a sympy expression
data/external/               Epoch + METR CC-BY datasets, committed with sha256 and download date
digitize/<src>/<fig>.yaml    reproducible digitization: figure URL + image hash, axis calibration, raw pixels
        │  uv run atlas build [--offline]
        ▼
atlas/ (Python)  schema → load+validate → forms codegen → fetch (fallback chain) → verify → derive → export → report
        ▼
web/src/generated/{forms.ts, types.ts}   web/public/data/atlas.json   results/*.json   README/paper tables
        ▼
web/ (Vite + TS + Plotly cartesian bundle, lazy-loaded + KaTeX)  →  GitHub Pages
reports/paper.pdf (pandoc → typst; figures exported from the site)   ·   HF dataset + collection
```

**One source of truth per thing:**
- **Formulas:** `data/forms.yaml` (sympy) generates the TS evaluators (sympy's JS code printer), the displayed LaTeX (`sympy.latex`) and the Python functions (`lambdify`). The equation shown on screen is therefore the same one being evaluated. Vitest checks the generated TS against golden values produced by Python. The few forms sympy can't print (e.g. the Hex clamp) are hand-written once in TS and checked against golden values from the paper.
- **Types:** pydantic generates JSON Schema, which generates `types.ts`. CI runs `git diff --exit-code` on the generated files.
- **Numbers in the README, paper and site prose** come only from templates (`{{law.params.alpha}}`). A pytest rule fails on raw digits in prose fields.

**Libraries**
- **Python:** pydantic, PyYAML (safe_load), httpx, beautifulsoup4, pypdfium2, pdfplumber (vector figure extraction), rapidfuzz, sympy, numpy, scipy, pillow, pytest, playwright (driving the installed Chrome).
- **Web:** vite, typescript, plotly.js-cartesian-dist-min (pin v4 if it exists on npm, else 3.x), katex, vitest.
- **UI code:** vanilla TS modules with a hash router.

## Data model (key fields)
**Source fields:**
- `id`, `title`, `authors`, `org`, `date`
- `type`: paper, blog, model-card, tech-report or dataset
- `url`, `arxiv_id` + pinned `version`, `doi`, `archive_url` (Wayback), `accessed`
- `license`: read from the arXiv abs page or the site, never typed by hand
- `tier`, `categories[]`
- `claim_strength`: law, trend or observation
- `vendor_reported` (bool)
- `supersedes[]`, `disputes[]`: these drive the "Where sources disagree" page
- `quotes[]`, `caveats[]` (each with `cites`), `explain{layman, expert}`, `bibtex`, `last_verified`

**Law fields:**
- `x`, `y`: quantity, unit, scale
- `setup`:
  - loss metric and unit (nats/token, bits/byte, error), eval set, tokenizer
  - `param_def`: non-embedding, total or active
  - `compute_unit` and FLOP convention, e.g. 6ND, PF-day = 8.64e19 FLOP
  - whether the law gives reducible or total loss
- `form` (a forms.yaml key)
- `params`: each `{value, se|ci?, locator}`
- `fit_method`
- `fit_range` per input
- `points[]`: each `{x, y, err?, provenance, locator}`

**Locator:** `{kind: abstract|section|equation|table|figure|appendix|text, ref, page?, version, anchor?}`. It deep-links into arXiv HTML, e.g. `#S3.T2`.

**Provenance levels.** Each level has its own marker shape and fill, never just a colour:
- `equation`
- `table`
- `text`
- `dataset`
- `digitized`: hollow markers with a reading-error band, taken in log space on log axes
- `schematic`: normalized axes where the source's axes are unlabelled

**Quote policy** (copyright-safe; enforced by pytest using the derived license):
- Sources that are not openly licensed: 1 quote, ≤15 words.
- CC-BY or CC0 sources: up to 3 quotes, ≤40 words each.
- Equations and numbers are re-typeset with locators.
- No figure images are copied or committed.
- CC BY-ND sources (e.g. the AI Index) are linked only.

## Verification pipeline
- **Fetch chain:**
  1. httpx, with a generic User-Agent, arXiv throttled to 1 request every 3 seconds, and pinned arXiv versions.
  2. Playwright with Chrome, for pages that render in JavaScript.
  3. The Wayback raw snapshot.
  4. `manual_verified{date, evidence_url, note}`.
  - 403 and 429 responses count as "blocked", not "dead".
  - Spot check done today: the article text is present in the raw HTML of openai.com, x.ai, anthropic.com, kimi.com and arXiv/ar5iv, and the Epoch and METR data files download directly.
- **Text sources:** arXiv HTML, then ar5iv, then PDF text via pypdfium2. Normalize unicode, ligatures, U+2212 minus, ×, thin spaces, soft hyphens and hyphenation.
- **Quote match:**
  - every digit token must match exactly;
  - then an exact substring match;
  - otherwise rapidfuzz partial_ratio ≥ 95 with `partial_ratio_alignment`, counted as near-verbatim;
  - otherwise fail.
- **Parameter check:** each value must appear as a normalized number token in the source, with mantissa and exponent compared separately. Values that live only in equations or figures are reported for manual review instead of failing.
- **Committed verdicts:** `results/verification.json` holds `{quote_sha256, status, method, fetched_url, version, content_sha256, match_offset, verified_at}`. CI runs offline and only checks that every quote and parameter has a verdict whose hash matches the current YAML. Stale verdicts are flagged. The full network verify runs locally.
- **Consistency tests** check that the extracted constants reproduce each source's own claims:
  - Chinchilla a=β/(α+β) ≈ 0.45 vs the reported 0.46.
  - Epoch replication gives about 20 tokens per parameter.
  - DeepSeek 0.1715 × 5.8316 ≈ 1, with exponents summing to 1 (DeepSeek uses M, FLOPs per token, so it gets a caveat on tokens per parameter).
  - Llama 3 predicts 402B parameters / 16.55T tokens at 3.8e25 FLOPs.
  - Jones: about 15× test-time compute per 10× train compute.
  - ScaleRL A matches its Table 1.
- **Known traps to resolve during extraction:**
  - Kaplan's constants differ between fits in the same paper.
  - The sign of Ling's d.
  - Weather exponent ranges conflict.
  - ARC o3 cost was repriced.
  - Densing: 3 vs 3.3 vs 3.5 months.
  - Sources published after June 2026 (Kimi K2.6, the METR Q4-2026 update and others) are verified only by fetch, and say so.
- **Digitizing:**
  - Prefer vector extraction from the arXiv PDF with pdfplumber, which reads exact marker coordinates and tick text.
  - Otherwise, use a calibration YAML: two ticks per axis, read from the image, plus pixel coordinates found by colour masking in the script.
  - The image is re-downloaded by URL and checked against its stored hash; the image itself is never committed.

## Website
**Design rules** (from the `dataviz` skill, read during planning):
- **Palette and categories.** The skill's validated 8-slot categorical palette, with separate light and dark steps, in fixed order, so there are exactly 8 categories. `validate_palette.js` is run for both modes.
- **Colour rules on charts.** No chart uses more than 8 colour series; beyond that use toggles or small multiples. Scatters with colour as the only identity cue carry at most 3 series, unless position also encodes identity.
- **Axes and marks.** No dual axes. A legend is always shown, plus direct labels when there are 4 or fewer series. Lines are 2px and markers at least 8px. Grid and axes stay recessive.
- **On every chart:**
  - a "How to read this chart" note and a generated text summary
  - log/linear toggles
  - a hover card with value, provenance and locator
  - a "Show data" table and a CSV download
  - a shaded fit range, dashed extrapolation, a warning badge when a slider leaves the fit range, and the number of orders of magnitude beyond the data
  - attribution on charts derived from Epoch or METR data
- **Performance and URLs.** Plotly is lazy-loaded on first view and purged on route change. Slider and axis state live in the URL, so "what if" views can be shared. On mobile: no scroll-zoom and the legend goes below the chart.

**Pages:**
1. **Home.**
   - The atlas map: every source plotted by date in 8 category lanes, with hover quotes and click-through.
   - Category cards.
   - A "what is a scaling law" primer with a live power-law demo.
2. **Eight chapters:**
   - Pretraining
   - Architecture and efficiency: MoE, precision, distillation, data-constrained, transfer, fine-tuning
   - Test-time compute
   - RL compute
   - Agents and swarms
   - Other modalities and domains: vision, CLIP, speech, mixed-modal, diffusion, robotics, recsys, protein, weather, NMT
   - Macro trends: compute, algorithmic progress, prices, hardware, time horizons, densing
   - Limits, critiques and safety: emergence vs mirage, BNSL, (Mis)Fitting, downstream unreliability, Ord's critiques, reward overoptimization, SAE scaling, inverse test-time scaling
3. **Law explorer** (featured entries):
   - the KaTeX equation (generated) and a constants table with deep-linked locators
   - a plot with sliders
   - points with provenance markers
   - the quote card with its verification badge
   - layman and expert text
   - setup and units
   - caveats and disputes
   - BibTeX
4. **Tools:**
   - Compute-optimal comparator: tokens per parameter vs C for Kaplan, Chinchilla approaches 1–3, Epoch replication, DeepSeek, Llama 3, MiniCPM, Farseer and the Porian steps.
   - Chinchilla calculator plus a loss-surface heatmap with iso-FLOP lines.
   - Exponent atlas: panels split by x variable (N, D, C) and by y metric, marked reducible vs total loss, with no pooled estimate.
   - Train vs test compute trade-off: Jones iso-Elo, Snell, Wu, and the o1 panels as schematic. Kept separate from training-FLOP axes unless the source itself combines them.
   - RL sigmoid explorer: ScaleRL variants, showing how the asymptote A shifts with the fit window.
   - Time-horizon explorer: METR data, with a chosen window giving the doubling time.
   - Epoch compute-trend explorer.
   - Agent-scaling board: More Agents, MacNet (illustrative parameters, flagged), Google's agent-systems study, Anthropic's multi-agent system, Kimi swarms (vendor-reported), Claude 4 parallel compute, "Debate or Vote", and Sinha's compounding-horizon math.
5. **"Where sources disagree"** (driven by data):
   - METR's doubling-time estimates over time, converted to days at 30.44 days per month.
   - Kaplan vs Chinchilla, with the Porian and Pearce & Song resolutions.
   - Chinchilla vs Epoch's replication.
   - More agents helps vs saturates.
   - RLVR pass@k crossover.
6. **Sources table:** search, filters, verification badges, and BibTeX export of the filtered rows.
7. **Methodology, glossary and about.** The footer shows atlas version, git SHA and build date.
8. **Static pages** generated by the Python export, one per law and per source. Each has a title, meta, `citation_*` and JSON-LD tags, the quote and the parameters table, works without JS, and is enhanced by JS. This is a later PR.

## Derived analyses (CPU only; protocol committed before running)
**A1. METR reproduction and sensitivity.**
- Refit the doubling time from the CC-BY `benchmark_results_1_1.yaml`, using SOTA points and excluding points with p50 > 16 h, as METR does.
- Compare with the estimates stored in the same file. As fetched today: from 2023, 128.7 days [104.4, 158.0]; all-time, 187.8 days.
- Main output: sensitivity to the fit window, the frontier filter and the definition of release date.
- This is framed as a reproduction. METR's CIs come from a hierarchical bootstrap, so a disagreement is reported, not over-interpreted.

**A2. Epoch compute growth.**
- Reproduce 4.1×/yr (90% CI 3.7–4.6) using Epoch's exact filter, with the dataset date stated.

**A3.** The consistency tests above.

**A4.** The descriptive exponent atlas.

Each analysis gets `reports/experiments/<name>/{experiment,learnings}.md`.

## Execution order (each phase is a branch, a PR and a merge, per your CLAUDE.md)
1. **Scaffold.**
   - `git init`, `uv init` + `uv python pin 3.13`, the Vite TS app, `.gitignore`, `.env.example`, `LICENSE` (MIT for code), `LICENSE-DATA` (CC-BY-4.0), `CITATION.cff`, `CHANGELOG.md`.
   - `gh repo create BurnyCoder/atlas-of-scaling-laws-in-ai --public`. Public is needed for free GitHub Pages.
2. **Protocol, before any extraction or refit.**
   - A one-page `reports/preregistration.md`: inclusion criteria, extraction protocol, provenance levels, verification thresholds, and the A1–A4 questions with what would count as a failed reproduction.
   - `reports/planned-runs.md`: the analysis matrix.
   - `reports/plan.md`, `progress.md`, a README skeleton, and `data/candidates.csv` built from the three surveys.
   - Push.
3. **Core, test-driven.**
   - schema, load, forms codegen, fetch chain, verify, export, with pytest and vitest
   - download the Epoch and METR data
   - four seed entries that exercise every provenance path:
     - Chinchilla: equation, table, and Epoch's replication as a dispute
     - METR: dataset
     - ScaleRL: table and sigmoid
     - o1: digitized and schematic
   - site skeleton: one chapter, the law explorer, the sources table and the compute-optimal comparator, which stress-tests the schema
   - CI, the Pages deploy, and a Playwright smoke test (every route renders, zero console errors)
   - Then freeze the schema; any later change ships with a migration script.
4. **Literature reviews.**
   - Run `atlas verify` over `candidates.csv` to fact-check every URL and quote, and resolve or drop the UNVERIFIED items.
   - Write `reports/literature-review.md` and `state-of-the-art-review.md`. Their tables are generated from the CSV.
5. **Content in eight category batches.**
   - Parallel general-purpose subagents, each writing only its own `data/sources/<id>.yaml` files.
   - For each batch: run `atlas verify`, I review every failure, and an independent subagent spot-checks a random 25% of the batch against the sources.
   - Each batch is its own PR.
6. **Tools and analyses.** The remaining tools, the atlas map, the disagreements page, A1–A4 and the static per-entry pages.
7. **QA.**
   - Visual QA in the built-in browser pane: light and dark themes, mobile, console, links.
   - A graph-crime audit.
   - A NeurIPS-style adversarial review of the whole thing, written to `reports/reviews/`, followed by fixes.
8. **Ship.**
   - README with generated tables, layman and expert text, an architecture diagram, data flow, how-to and a to-do list.
   - `docs/`, `AGENTS.md`.
   - `paper.pdf` (pandoc with typst) and `summary.md`.
     - The paper has about 8 figures, exported locally from the site's `?export=1` routes.
     - It names Libor "Burny" Burian as author, carries today's date and has the AI statement at the bottom.
   - HF dataset `BurnyCoder/atlas-of-scaling-laws-in-ai` with a card noting the third-party quotes, inside a collection.
   - Final Pages deploy.
9. **Final check.** Triple fact-check, the CLAUDE.md compliance checklist, and update `progress.md`.

Approving this plan also approves:
- creating the public repo and Pages site;
- downloading the CC-BY data files: Epoch `notable_ai_models.csv` and `ml_hardware.csv`, and METR `benchmark_results_1_1.yaml`;
- publishing the HF dataset.

Your CLAUDE.md rules that do not apply here (you ruled out GPU and models): training, seeds and sweeps, the training dashboard, and HF model uploads.

Rough duration: about one working day of agent time. The first deployed version, with the seeds, one chapter and the comparator, lands at the end of phase 3.

## Verification of the finished work
- `uv run pytest`: schema, quote limits, prose digit rule, normalization, matching, consistency, refits on fixtures, and offline verdict freshness.
- `npm test`: generated forms vs Python golden values.
- `npm run build`, plus the Playwright smoke test.
- `uv run atlas build --offline` regenerates atlas.json, the results and the README/paper tables in one command.
- `uv run atlas verify` must show 100% of quotes as verbatim, near-verbatim or documented-manual.
- The browser-pane walkthrough of every route has zero console errors.
- The live GitHub Pages URL loads.
