"""Export the atlas as a Hugging Face dataset (flat CSV tables + atlas.json + dataset card).

Global context: the atlas is published as a dataset on the Hugging Face Hub so it can be loaded with
`datasets.load_dataset`. The tables are flattened from the same validated export the website reads;
the card's numbers are computed here. Dataset card format:
https://huggingface.co/docs/hub/datasets-cards and multi-config CSV layout:
https://huggingface.co/docs/hub/datasets-manual-configuration
"""

from __future__ import annotations

import csv
import logging
from pathlib import Path

from atlas.export import build_export
from atlas.load import ROOT, load_all
from atlas.verify import load_verdicts

log = logging.getLogger(__name__)

OUT = ROOT / "build" / "hf"
REPO = "BurnyCoder/atlas-of-scaling-laws-in-ai"


def _write(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run(out: Path = OUT) -> int:
    """Write build/hf/ with the tables, atlas.json and README.md (dataset card)."""
    export = build_export(load_all(), load_verdicts(ROOT / "results" / "verification.json"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "atlas.json").write_text(export.model_dump_json(indent=1), encoding="utf-8", newline="\n")
    sources, laws, constants, points, quotes = [], [], [], [], []
    for s in export.sources:
        sources.append([s.id, s.title, "; ".join(s.authors), s.org, s.date.isoformat(), s.type, s.url, s.arxiv_id or "", s.arxiv_version or "", s.license, s.tier, "; ".join(s.categories), s.claim_strength, s.vendor_reported, s.post_cutoff, len(s.laws)])
        for i, q in enumerate(s.quotes):
            quotes.append([s.id, q.text, q.locator.kind, q.locator.ref, s.verification.get(f"quotes.{i}").status if f"quotes.{i}" in s.verification else "missing"])
        for li, law in enumerate(s.laws):
            laws.append([s.id, law.id, law.name, law.form or "", law.x.label, law.x.unit, law.x.scale, law.y.label, law.y.unit, law.y.scale, law.setup.metric, law.setup.param_def, law.setup.loss_kind, (law.x.fit_range or ("", ""))[0], (law.x.fit_range or ("", ""))[1]])
            for kind, items in (("param", law.params), ("stat", law.stats)):
                for name, p in items.items():
                    v = s.verification.get(f"laws.{li}.{kind}s.{name}")
                    constants.append([s.id, law.id, kind, name, p.value, p.se if p.se is not None else "", (p.ci or ("", ""))[0], (p.ci or ("", ""))[1], p.locator.kind, p.locator.ref, v.status if v else "missing"])
            for p in law.points:
                points.append([s.id, law.id, p.x, p.y, (p.y_err or ("", ""))[0], (p.y_err or ("", ""))[1], p.label, p.series, p.provenance, p.locator.ref])
    _write(out / "sources.csv", ["id", "title", "authors", "org", "date", "type", "url", "arxiv_id", "arxiv_version", "license", "tier", "categories", "claim_strength", "vendor_reported", "post_cutoff", "n_laws"], sources)
    _write(out / "laws.csv", ["source_id", "law_id", "name", "form", "x_label", "x_unit", "x_scale", "y_label", "y_unit", "y_scale", "metric", "param_def", "loss_kind", "fit_lo", "fit_hi"], laws)
    _write(out / "constants.csv", ["source_id", "law_id", "kind", "name", "value", "se", "ci_low", "ci_high", "locator_kind", "locator_ref", "verification"], constants)
    _write(out / "points.csv", ["source_id", "law_id", "x", "y", "y_low", "y_high", "label", "series", "provenance", "locator_ref"], points)
    _write(out / "quotes.csv", ["source_id", "text", "locator_kind", "locator_ref", "verification"], quotes)
    m = export.meta
    card = f"""---
license: cc-by-4.0
pretty_name: Atlas of Scaling Laws in AI
language: [en]
tags: [scaling-laws, meta-research, test-time-compute, reinforcement-learning, multi-agent, ai-trends]
size_categories: [1K<n<10K]
configs:
- config_name: sources
  data_files: sources.csv
- config_name: laws
  data_files: laws.csv
- config_name: constants
  data_files: constants.csv
  default: true
- config_name: points
  data_files: points.csv
- config_name: quotes
  data_files: quotes.csv
---

# Atlas of Scaling Laws in AI (dataset)

A curated database of scaling laws reported across AI, checked against the source texts (by script, or by hand where a value is printed only in an image): pretraining, architecture and efficiency, test-time compute, RL compute, agents and swarms, other modalities, macro trends, and critiques. It is the data behind the interactive atlas at https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/ (code: https://github.com/{REPO}).

Version {m.atlas_version}, built {m.build_date} from commit `{m.git_sha}`: {m.n_sources} sources, {m.n_laws} laws and measurements, {len(constants)} constants and statistics, {m.n_points} points, {m.n_quotes} quotes.

## Tables
- `sources`: one row per paper, post, report or dataset (metadata, license, chapter, claim strength).
- `laws`: one row per reported relationship (functional form, axes, setup, fitted range).
- `constants`: fitted constants (`param`) and reported statistics (`stat`) with uncertainty, exact location in the source, and verification status.
- `points`: plotted values with provenance (`table`, `text`, `dataset`, `digitized`, `schematic`).
- `quotes`: short verbatim quotes with locator and verification status.
- `atlas.json`: the complete export, including functional forms (as LaTeX) and explanations.

## How it was made
Each source was curated into a YAML file following a pre-registered protocol. A script fetches every source and checks each quote (verbatim after typographic normalization), each constant and each tabulated value against the source text, and arXiv metadata against arXiv. The `verification` column records the verdict: `verbatim` or `near` (quote found), `found` (the number is written somewhere in the source text, not necessarily at the cited location), `weak` (a common number found without describing words nearby, which is weak evidence) or `manual` (the script could not find it, for example because it is printed only in an equation image or a figure; a person checked it and recorded where). No verdict establishes a value's meaning (symbol, unit, axis, sign). An adversarial review read a sample of sources for meaning; the sample was drawn with a seed but its ids were not recorded and were reconstructed afterwards, so its randomness cannot be verified. Its errors were fixed and every curation batch was re-checked (`reports/reviews/`). Digitized points come from reproducible calibration files. See the repository's `reports/preregistration.md` and `docs/adding-a-source.md`.

## Licensing and attribution
The curation (structure, metadata, extracted values, explanations) is CC BY 4.0, by Libor "Burny" Burian. Verbatim quotes remain the copyright of their authors and are included as short, attributed scholarly quotations. Trend data derived from Epoch AI (epoch.ai) and METR (metr.org) is used under CC BY 4.0. Always cite the original source of any law you use; each source row has its URL.
"""
    (out / "README.md").write_text(card, encoding="utf-8", newline="\n")
    log.info("wrote Hugging Face dataset to %s (%d sources, %d constants, %d points)", out.relative_to(ROOT), len(sources), len(constants), len(points))
    return 0
