# Architecture

The atlas has two halves: a Python data pipeline (`src/atlas/`, run with `uv run atlas <command>`) and a static website (`web/`, Vite + TypeScript + Plotly). The pipeline is the only writer of the data the website reads. Every quote, constant and tabulated value it writes carries a verification verdict against its source; the derived analyses are computed from those values and from committed datasets.

```mermaid
flowchart LR
  subgraph Curation["Curation (humans and agents)"]
    Y["data/sources/*.yaml<br/>one file per source"]
    F["data/forms.yaml + forms.d/<br/>each law shape once, in sympy"]
    D["digitize/*.yaml<br/>figure calibrations"]
    X["data/external/<br/>Epoch + METR CC-BY data (sha256)"]
  end
  subgraph Pipeline["Python pipeline (src/atlas)"]
    L["load + validate<br/>schema.py, load.py, policy.py"]
    V["verify<br/>fetch.py (httpx, then Chrome, then Wayback), verify.py"]
    G["forms codegen<br/>forms.py (sympy to TS, LaTeX, Python)"]
    R["derive<br/>A1 METR, A2 Epoch, A3 consistency"]
    E["export<br/>export.py, static pages"]
    P["report, figures, paper, hf-export"]
  end
  subgraph Outputs
    J["web/public/data/atlas.json"]
    T["web/src/generated/<br/>forms.ts, types.ts"]
    RES["results/*.json<br/>verification.json"]
    S["Website (GitHub Pages)"]
    PDF["reports/paper.pdf"]
    HF["Hugging Face dataset"]
  end
  Y --> L
  F --> L
  D --> L
  X --> L
  L --> V --> RES
  L --> G --> T
  X --> R --> RES
  L --> E
  RES --> E --> J --> S
  T --> S
  S --> P --> PDF
  E --> HF
```

## Pipeline phases

| Command | Module | What it does |
|---|---|---|
| `atlas build [--strict]` | `load.py`, `forms.py`, `export.py` | Validates every source file and generates the TS formula evaluators and types. Writes `atlas.json` and the static pages, and copies the derived results (`results/a*.json`, `results/r1_review.json`) next to it for the site. With `--strict` (used in CI), it fails if any quote, constant or tabulated value lacks a passing verdict for its current content. |
| `atlas verify [--source ids] [--no-save]` | `fetch.py`, `verify.py` | Fetches each source: the pinned arXiv version (HTML, then ar5iv, then PDF), or the web page via httpx, then Playwright with Chrome, then Wayback. Checks each quote (verbatim, or near-verbatim with identical digits), each constant and tabulated value (written somewhere in the source text: `found`; a common number without describing words nearby: `weak`; not found but checked by a person and recorded in a `manual` note: `manual`), and arXiv metadata. Writes `results/verification.json`. |
| `atlas grep <id or url> <regex>` | `cli.py` | Prints the normalized source text around matches. This is the curation aid. |
| `atlas meta <arxiv_id>` | `fetch.py` | Prints the title, authors, v1 date, latest version and license from arXiv. |
| `atlas digitize <calibration.yaml>` | `digitize.py` | Finds tick marks and markers in a figure image. Converts pixels to data, including unnumbered log axes via the minor-tick pattern. Writes the points back into the calibration file. |
| `atlas derive metr\|epoch\|consistency\|review\|control\|audit2\|all` | `derive.py` | Runs the pre-registered reproductions A1 and A2 and the consistency quantities A3 (`results/a*.json`), the error rate of review 1 (`results/r1_review.json`), the negative control of the number matcher (`results/verification_control.json`) and the census of audit 2 (`results/audit2_review.json`). |
| `atlas report` | `report.py` | Regenerates every `<!-- BEGIN atlas:... -->` block in README.md and `reports/` from the data and results. |
| `atlas figures` | `figures.py` | Exports the website's own charts, using the light theme, as SVG for the paper and PNG for the README. |
| `atlas paper` | `paper.py` | Builds `reports/paper.pdf` with pandoc and typst. The bibliography is generated from source metadata. |
| `atlas hf-export` | `hf.py` | Writes the Hugging Face dataset (CSV tables, `atlas.json`, card) to `build/hf/`. |

## Single sources of truth

- **Equations.** Each functional form is written once in sympy. The LaTeX shown and the JS evaluated are both generated from it, and vitest checks the JS against Python golden values.
- **Types.** The pydantic models generate a JSON Schema, which generates the TypeScript types. CI fails if the generated files are stale.
- **Numbers in prose.** Numbers enter prose only through templates (`{{law.param}}`) or generated report blocks.
- **Figures.** The paper and README images are exported from the site's charts, not redrawn.

## Website

- **Routing.** Hash routes cover home, overview, chapters, sources, tools, methodology, glossary and disagreements; `web/src/main.ts` holds the router.
- **Law explorer.** `web/src/charts/lawChart.ts` draws the curve from the generated evaluator (solid inside the fitted range, dashed outside, dotted everywhere when no range is stated), points with provenance markers, sliders with extrapolation warnings, and a data table with CSV download.
- **Tools.** `web/src/tools/` holds the cross-source tools: compute-optimal allocation, time horizons (A1), compute trends (A2), exponent atlas and the RL map.
- **Colors** come from the dataviz skill's validated 8-slot palette, one slot per chapter, with separate light and dark steps.
- **Plotly** loads lazily as the cartesian bundle, so the main bundle stays small.

## Testing

| Suite | Command | Covers |
|---|---|---|
| pytest | `uv run pytest -m "not site"` | Schema, policy, normalization, quote matching, digitizer (synthetic figure), forms, consistency checks (A3), reproductions (synthetic), verdict freshness, dataset hashes |
| vitest | `npm --prefix web test` | Generated forms vs Python golden values, curve model, formatting |
| smoke | `uv run pytest -m site` (after `npm --prefix web run build`) | Every route in Chrome with zero console errors; charts present; static pages |
