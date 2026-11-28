# Notes for coding agents

This repository is an atlas of scaling laws. Its value depends on every number being traceable to a source, so the rules below are enforced by the pipeline and CI.

## Ground rules
- **Never type a number from memory.** Constants, statistics, points and quotes must come from the source text. Use `uv run atlas grep <arxiv-id or url> "<regex>"` to see the exact normalized text that verification uses.
- **One source per file.** Each source lives in `data/sources/<id>.yaml`, and the id must equal the file name. Follow [docs/adding-a-source.md](docs/adding-a-source.md).
- **Metadata from arXiv.** Copy it from `uv run atlas meta <arxiv-id>`; verification compares title, first author, v1 date, license and pinned version.
- **No numbers in prose.** Explanations, summaries, notes, caveats and dispute notes contain no digits and no spelled-out magnitudes. Use `{{law-id.param}}` templates.
- **Quote limits:** sources that are not openly licensed get 1 quote of 15 words or fewer; CC BY or CC0 sources get up to 3 quotes of 40 words or fewer.
- **Equations.** Write a new functional form in `data/forms.yaml` or `data/forms.d/*.yaml` as a sympy expression, declare every symbol, and include an `example`. Never hand-write TypeScript evaluators; `atlas build` generates them.
- **Cross-references.** Caveats and disputes cite source ids that exist.
- **Report, don't correct.** Do not adjust data to make a check pass; record inconsistencies as caveats or A3 findings.

## Workflow
```
uv run atlas build                      # validate + generate + export
uv run atlas verify --source <ids>      # network; writes results/verification.json
uv run pytest -m "not site"             # includes verdict freshness and consistency checks
npm --prefix web test && npm --prefix web run build && uv run pytest -m site
uv run atlas report                     # regenerate numeric blocks in README.md and reports/
```

CI runs offline. It fails if any quote, constant or tabulated value lacks a passing verdict for its current content, or if generated files (`web/src/generated/`) are stale.

## Where things are
- [docs/architecture.md](docs/architecture.md): module map and data flow.
- [reports/preregistration.md](reports/preregistration.md): protocol.
- [reports/experiments/](reports/experiments/): analyses A1 to A3.
- [data/overview.yaml](data/overview.yaml): the curated overview page; overlaid laws must share axis units.
