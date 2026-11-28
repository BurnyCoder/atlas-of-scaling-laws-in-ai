"""Export of the validated atlas to the website (atlas.json, JSON Schema, generated forms).

Global context: the last pipeline phase. It converts each validated Source into a SourceOut:
* prose templates such as {{law.param}} are replaced by the stored constants;
* dataset-backed points are computed from data/external/ (atlas.datasets);
* BibTeX is generated from verified metadata;
* the per-item verification status is attached for the site's badges.
It then writes web/public/data/atlas.json plus the JSON Schema that generates the TypeScript types,
so the site renders only data that passed `atlas.load.load_all`.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
from pathlib import Path

from atlas import __version__
from atlas.datasets import EXTRACTORS
from atlas.forms import write_generated
from atlas.load import ROOT, Atlas
from atlas.policy import resolve_templates
from atlas.schema import (
    CATEGORY_DESCRIPTIONS,
    CATEGORY_TITLES,
    AtlasOut,
    CategoryOut,
    FormOut,
    MetaOut,
    Source,
    SourceOut,
    VerdictOut,
)
from atlas.verify import item_statuses

KNOWLEDGE_CUTOFF = dt.date(2026, 6, 30)  # sources after this are verified by fetch only (see methodology)
WEB_DATA = ROOT / "web" / "public" / "data"
WEB_GENERATED = ROOT / "web" / "src" / "generated"


def git_sha() -> str:
    """Short commit hash of the working tree, or 'unknown' outside git."""
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True, cwd=ROOT).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def bibtex(source: Source) -> str:
    """BibTeX entry generated from the source's (verified) metadata."""
    kind = "article" if source.type == "paper" else "misc"
    fields = {
        "title": "{" + source.title + "}",
        "author": " and ".join(source.authors),
        "year": str(source.date.year),
        "url": source.url,
    }
    if source.arxiv_id:
        fields.update(eprint=source.arxiv_id, archivePrefix="arXiv", journal=f"arXiv preprint arXiv:{source.arxiv_id}")
    else:
        fields["howpublished"] = source.org
    fields["note"] = f"Accessed {source.accessed.isoformat()}"
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields.items())
    return f"@{kind}{{{source.id},\n{body}\n}}"


def _resolve_prose(source: Source) -> Source:
    """Copy of `source` with every prose template replaced by its constant."""
    data = source.model_dump()
    data["explain"]["layman"] = resolve_templates(source.explain.layman, source)
    data["explain"]["expert"] = resolve_templates(source.explain.expert, source)
    for caveat in data["caveats"]:
        caveat["text"] = resolve_templates(caveat["text"], source)
    for dispute in data["disputes"]:
        dispute["note"] = resolve_templates(dispute["note"], source)
    for law in data["laws"]:
        law["summary"] = resolve_templates(law["summary"], source)
        law["notes"] = resolve_templates(law["notes"], source)
    return Source.model_validate(data)


def _with_dataset_points(source: Source) -> Source:
    """Copy of `source` whose dataset-backed laws carry their computed points."""
    if not any(law.dataset for law in source.laws):
        return source
    data = source.model_copy(deep=True)
    for law in data.laws:
        if law.dataset:
            extractor = EXTRACTORS[law.dataset.extractor]
            law.points = law.points + extractor(ROOT / law.dataset.file, dict(law.dataset.options))
    return data


def source_out(source: Source, verdicts: dict[str, dict]) -> SourceOut:
    """Build the exported form of one source."""
    statuses = {path: VerdictOut(**v) for path, v in item_statuses(source, verdicts).items()}
    resolved = _with_dataset_points(_resolve_prose(source))
    return SourceOut(
        **resolved.model_dump(),
        bibtex=bibtex(source),
        post_cutoff=source.date > KNOWLEDGE_CUTOFF,
        verification=statuses,
    )


def build_export(atlas: Atlas, verdicts: dict[str, dict]) -> AtlasOut:
    """Assemble the complete website data object."""
    sources = [source_out(s, verdicts) for s in atlas.sources]
    meta = MetaOut(
        atlas_version=__version__,
        git_sha=git_sha(),
        build_date=dt.date.today().isoformat(),
        n_sources=len(sources),
        n_laws=sum(len(s.laws) for s in sources),
        n_quotes=sum(len(s.quotes) for s in sources),
        n_points=sum(len(law.points) for s in sources for law in s.laws),
    )
    categories = [
        CategoryOut(id=cid, title=title, description=CATEGORY_DESCRIPTIONS[cid], slot=i + 1)
        for i, (cid, title) in enumerate(CATEGORY_TITLES.items())
    ]
    forms = [FormOut(id=f.id, name=f.name, description=f.description, inputs=f.inputs, params=f.params, output=f.output, latex=f.latex, exponents=f.exponents) for f in atlas.forms.values()]
    return AtlasOut(meta=meta, categories=categories, forms=forms, sources=sources)


def write_export(atlas: Atlas, verdicts: dict[str, dict], data_dir: Path = WEB_DATA, generated_dir: Path = WEB_GENERATED) -> list[Path]:
    """Write atlas.json, the JSON Schema and the generated form evaluators; return written paths."""
    data_dir.mkdir(parents=True, exist_ok=True)
    generated_dir.mkdir(parents=True, exist_ok=True)
    export = build_export(atlas, verdicts)
    atlas_path = data_dir / "atlas.json"
    atlas_path.write_text(export.model_dump_json(), encoding="utf-8", newline="\n")
    schema_path = generated_dir / "atlas.schema.json"
    schema = draft07_tuples(AtlasOut.model_json_schema(mode="serialization"))
    schema_text = json.dumps(schema, indent=1, sort_keys=True) + "\n"
    schema_path.write_text(schema_text, encoding="utf-8", newline="\n")
    return [atlas_path, schema_path, *copy_results(data_dir), *write_generated(atlas.forms, generated_dir)]


def copy_results(data_dir: Path) -> list[Path]:
    """Publish the derived analyses (results/a*.json) next to atlas.json for the site's tools."""
    out_dir = data_dir / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for path in sorted((ROOT / "results").glob("a[0-9]_*.json")):
        target = out_dir / path.name
        target.write_text(path.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        written.append(target)
    return written


def draft07_tuples(node: object) -> object:
    """Rewrite JSON Schema 2020-12 tuples (`prefixItems`, emitted by pydantic) as draft-07 tuples
    (`items` as a list), which json-schema-to-typescript turns into typed TS tuples like [number, number]."""
    if isinstance(node, dict):
        out = {k: draft07_tuples(v) for k, v in node.items()}
        if "prefixItems" in out:
            out["items"] = out.pop("prefixItems")
            out["additionalItems"] = False
        return out
    if isinstance(node, list):
        return [draft07_tuples(v) for v in node]
    return node


def slug(text: str) -> str:
    """URL-safe slug, used for anchors."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
