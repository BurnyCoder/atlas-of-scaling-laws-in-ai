# Notes for coding agents

This repository is an atlas of scaling laws. Its value depends on every number being traceable to a source, so the rules below are enforced by the pipeline and CI.

## Ground rules
- **Never type a number from memory.** Constants, statistics, points and quotes must come from the source text. Use `uv run atlas grep <arxiv-id or url> "<regex>"` to see the exact normalized text that verification uses.
- **One source per file.** Each source lives in `data/sources/<id>.yaml`, and the id must equal the file name. Follow [docs/adding-a-source.md](docs/adding-a-source.md).
- **Metadata from arXiv.** Copy it from `uv run atlas meta <arxiv-id>`; verification compares title, first author, v1 date, license and pinned version.
- **No numbers in prose.** Explanations, law summaries and law notes, caveats, dispute notes and overview notes contain no digits and no spelled-out magnitudes. Use `{{law-id.param}}` templates.
- **What a verdict means.** `found` means the number is written somewhere in the source text, not that it sits at the locator or means what the atlas says; `weak` is a common number found without describing words nearby; `manual` means the script did not find it and a person checked it. Never describe weak or manual items as found by the machine.
- **Quote limits:** sources that are not openly licensed get 1 quote of 15 words or fewer; CC BY, CC BY-SA, CC BY-NC, CC BY-NC-SA or CC0 sources get up to 3 quotes of 40 words or fewer.
- **Equations.** Write a new functional form in `data/forms.yaml` or `data/forms.d/*.yaml` as a sympy expression, declare every symbol, include an `example`, and give an `exponent_kind` whenever you list `exponents`. Never hand-write TypeScript evaluators; `atlas build` generates them.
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
- [reports/experiments/](reports/experiments/): analyses A1 to A4 and the review error rate R1 (summary in `experiments.md`; A1 to A3 have their own folders).
- [data/overview.yaml](data/overview.yaml): the curated overview page; overlaid laws must share axis units.
