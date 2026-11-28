# Adding a source to the atlas

This is the curation procedure. It implements the protocol in [reports/preregistration.md](../reports/preregistration.md). Each step is checked by the pipeline, so mistakes in quotes, digits and metadata surface as errors rather than silently reaching the site. The pipeline cannot check meaning (which symbol, unit, axis or sign a value has), so read each value in its table or sentence before recording it.

## 1. One YAML file per source

Create `data/sources/<id>.yaml`. The id format is `<firstauthorlastname><year><shortname>`, e.g. `kaplan2020` or `khatri2025scalerl`, and it must equal the file name. Copy the structure of these existing files:

| Example | What it shows |
|---|---|
| [`hoffmann2022.yaml`](../data/sources/hoffmann2022.yaml) | A fitted law with constants, tabulated points, exponent-only laws, caveats |
| [`besiroglu2024.yaml`](../data/sources/besiroglu2024.yaml) | A replication that `disputes` another source; standard errors; CC BY quotes |
| [`khatri2025scalerl.yaml`](../data/sources/khatri2025scalerl.yaml) | Many variants of one law (YAML anchors), a stats-only law, an unreported input as a slider |
| [`metr2026timehorizons.yaml`](../data/sources/metr2026timehorizons.yaml) | A trend from a committed dataset (`dataset:` extractor) with stats verified against the data file |
| [`openai2024o1.yaml`](../data/sources/openai2024o1.yaml) | A blog post with digitized figure points (`digitize/openai2024o1/compute.yaml`) and text stats |
| [`ord2025rlscale.yaml`](../data/sources/ord2025rlscale.yaml) | A short catalog entry (critique) with stats only |

The field definitions are in [`src/atlas/schema.py`](../src/atlas/schema.py). Unknown keys are rejected.

## 2. Metadata comes from the source, never from memory

- **arXiv papers.** Run `uv run atlas meta <arxiv_id>` and copy the title, authors, v1 date (`date`) and `license`. `atlas verify` fails if the title, the first author's last name, the v1 date or the license differs from arXiv's record, or if the pinned version is later than arXiv's latest.
  - `arXiv-nonexclusive` is arXiv's default license.
  - Pin `arxiv_version` to the version you read (usually the latest); verification reads that version.
- **Blogs and model posts.**
  - `date`: the publication date printed on the page.
  - `license`: `all-rights-reserved`, unless the page links a Creative Commons license. If CC applies only to the data or plots, set `license_note`.
  - `vendor_reported: true`: set this when a company reports results about its own product.
- **Tier.**
  - `featured`: the source gives constants, tables, released data, or a figure that can be digitized.
  - `catalog`: a short entry with a quote and stats.

## 3. Find exact text with `atlas grep`

```
uv run atlas grep <arxiv_id|url> "<regex>" ["<regex>" ...] [--version N] [--context 240]
```

This prints the normalized source text around each match, which is the same text verification uses. Copy quotes and numbers from this output, not from memory or summaries. arXiv HTML renders equations as LaTeX alttext, e.g. `E=1.69 , A=406.4`.

## 4. Quotes (copyright-safe, enforced)

- **Not openly licensed** (`arXiv-nonexclusive`, `all-rights-reserved`, ND licenses): exactly 1 quote of ≤15 words.
- **CC BY / CC BY-SA / CC BY-NC / CC BY-NC-SA / CC0:** up to 3 quotes of ≤40 words each.
- **Pick the key claim**, usually from the abstract or a caption.
- **Copy it verbatim.** Verification accepts typographic differences only. A near match must keep every digit identical.
- **Add a `locator`** (`kind: abstract|section|equation|table|figure|caption|appendix|text|page|dataset`, `ref: "Table 2"`). A constant with `kind: dataset` is checked against the law's committed data file instead of the source text.

## 5. Laws, constants, points and stats

- **Fitted functional form** (`claim_strength: law`):
  - Set `form:` to a key of `data/forms.yaml` (or `data/forms.d/*.yaml`).
  - Add one `params:` entry per form constant, each with `value` and `locator`, plus `se`/`ci` if reported.
  - Exactly one form input goes on `x` (via `x.symbol`). Every other input goes under `other_inputs` with a `default` slider value.
  - Set `x.fit_range` when the paper states the range of the data. Otherwise set a display-only `x.plot_range`.
- **New functional form.** Add it to your batch file `data/forms.d/<batch>.yaml`, never to the shared file.
  - Use the same fields as `data/forms.yaml`, and declare every symbol.
  - Add `exponents:` where a parameter is the exponent of an input, and then an `exponent_kind` (`decay_reducible`, `decay_total`, `growth` or `inner`, defined in `src/atlas/forms.py`); the build fails without it.
  - Add an `example:` vector with realistic values.
- **Tabulated or stated numbers** go in `points:` with `provenance: table` or `text`. Both `x` and `y` must be written in the source; scale words such as "1.5 Trillion" are understood.
- **Reported statistics that are not form constants** go in `stats:`, verified like constants. Examples: doubling time, R², "90.2% better", accuracy at k samples. A law may have only `stats`.
- **Figures without numbers.** Prefer leaving them out. If the figure is central, digitize it:
  1. Download the image to `digitize/<id>/<name>.png` (gitignored).
  2. View it, then write a calibration YAML next to it, modelled on `digitize/openai2024o1/compute.yaml`.
  3. Run `uv run atlas digitize digitize/<id>/<name>.yaml`.
  4. Reference the result with `dataset: {file: digitize/<id>/<name>.yaml, extractor: digitized, options: {panel: <id>}}`.
- **Setup is mandatory.** State the metric and unit, eval set, `param_def` (non-embedding / total / active), compute unit and FLOP convention, and whether the loss is reducible or total. Write `unknown` rather than guessing.

## 6. Prose rule (enforced): no hand-typed numbers

Prose in `explain`, a law's `summary` and `notes`, `caveats` and `disputes` must not contain digits; the same rule applies to notes in `data/overview.yaml`. (`setup.notes` and the `note` of a single constant or point are not checked and may cite numbers.) Spelled-out magnitudes ("seventy million", "three times") are also flagged. Put numbers in prose only through templates:

- `{{<law-id>.<param-or-stat>}}`
- `{{<law-id>.<param>:.2f}}`, with a Python format spec

The checker ignores:

- calendar years;
- references such as "Table 2", "Approach 1", "Figure 4";
- names listed in `data/names.yaml` or in your batch file `data/names.d/<batch>.yaml`, e.g. "GPT-4", "pass@1". Add model names there; never add a bare number.

Write `explain.layman` for a smart non-specialist, and `explain.expert` with the technical content. Each `caveat` must cite source ids (or `self`). Cite only sources that exist in `data/sources/`.

## 7. Validate and verify

```
uv run atlas build                                  # schema, cross-references, quote and prose policy
uv run atlas verify --source <id> [<id> ...] --no-save   # fetch the source; check every quote/constant/point
```

- Fix every `FAIL` and every metadata problem. Re-read the source; never adjust a value to make it pass unless the source says so.
- If a value is only in an equation image or figure and cannot be matched in the text, add a `manual: {date, evidence_url, note}` to that item explaining where it is. Its verdict is then `manual`, which the site counts separately from values the script found.
- A common number (a whole number below 100, or a decimal with one or two significant digits) found without at least two describing words nearby gets the verdict `weak` (the describing words are taken from the constant's name, the law's name and the constant's `note`). A weak verdict passes CI but is weak evidence; read the value at its locator yourself.
- When the batch is final, the maintainer runs `uv run atlas verify` without `--no-save` to record the verdicts. CI then requires a passing verdict for every item.
