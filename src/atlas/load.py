"""Loading and cross-validation of the curated source files.

Global context: `atlas build` and pytest both call `load_all`, which (1) validates each
data/sources/<id>.yaml against atlas.schema.Source, (2) checks relations between files and against
data/forms.yaml (`cross_errors`), and (3) applies the curation policy (atlas.policy). Any error
stops the build, so the website never renders unvalidated data.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from atlas.forms import Form, load_forms
from atlas.policy import prose_errors, quote_errors
from atlas.schema import Source
from atlas.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def load_source(path: Path) -> Source:
    """Validate one source file; its `id` must equal the file name stem."""
    source = Source.model_validate(load_yaml(path))
    if source.id != path.stem:
        raise ValueError(f"{path.name}: id '{source.id}' must equal the file name stem '{path.stem}'")
    return source


def load_names(path: Path) -> list[str]:
    """Allow-listed names containing digits (e.g. 'GPT-4', 'Llama 3') for the prose rule.

    Reads data/names.yaml plus data/names.d/*.yaml (per-batch additions).
    """
    names = list(load_yaml(path) or []) if path.exists() else []
    for extra in sorted((path.parent / "names.d").glob("*.yaml")):
        names += list(load_yaml(extra) or [])
    return names


def cross_errors(sources: list[Source], forms: dict[str, Form]) -> list[str]:
    """Errors in relations between sources and forms (references, params, inputs)."""
    errors: list[str] = []
    ids = [s.id for s in sources]
    known = set(ids) | {"self"}
    duplicates = {i for i in ids if ids.count(i) > 1}
    errors += [f"duplicate source id {d}" for d in sorted(duplicates)]
    for src in sources:
        refs = [*src.supersedes, *(d.id for d in src.disputes), *(c for cav in src.caveats for c in cav.cites)]
        errors += [f"{src.id}: unknown source reference '{r}'" for r in refs if r not in known]
        law_ids = [law.id for law in src.laws]
        errors += [f"{src.id}: duplicate law id '{i}'" for i in set(law_ids) if law_ids.count(i) > 1]
        for law in src.laws:
            where = f"{src.id}/{law.id}"
            if law.form is None:
                if law.params:
                    errors.append(f"{where}: params given but no form")
                if not law.points and law.dataset is None and not law.stats:
                    errors.append(f"{where}: a law without a form needs points, a dataset or reported stats")
                continue
            if law.form not in forms:
                errors.append(f"{where}: unknown form '{law.form}'")
                continue
            form = forms[law.form]
            missing = set(form.params) - set(law.params)
            extra = set(law.params) - set(form.params)
            if missing or extra:
                errors.append(f"{where}: params mismatch with form {form.id}: missing {sorted(missing)}, extra {sorted(extra)}")
            given_inputs = {law.x.symbol, *law.other_inputs}
            if given_inputs != set(form.inputs):
                errors.append(f"{where}: inputs {sorted(map(str, given_inputs))} must equal form inputs {form.inputs}")
            if law.x.fit_range is None and law.x.plot_range is None and not law.points and law.dataset is None:
                errors.append(f"{where}: a form without fit_range or points needs x.plot_range to be drawn")
            errors += [
                f"{where}: other input '{k}' needs a default slider value"
                for k, axis in law.other_inputs.items()
                if axis.default is None
            ]
    return errors


@dataclass
class Atlas:
    """Everything loaded and validated: sources (sorted by date) and forms."""

    sources: list[Source]
    forms: dict[str, Form]


def load_selected(ids: list[str], data_dir: Path = DATA) -> Atlas:
    """Load and fully check only the sources `ids` (used by `atlas verify --source` while other
    files are being edited). Cross-references may point to any file present in data/sources/."""
    forms = load_forms(data_dir / "forms.yaml")
    names = load_names(data_dir / "names.yaml")
    sources = [load_source(data_dir / "sources" / f"{i}.yaml") for i in ids]
    present = {p.stem for p in (data_dir / "sources").glob("*.yaml")}
    placeholders = [s for s in present if s not in ids]
    errors = [e for e in cross_errors(sources, forms) if not any(f"'{p}'" in e for p in placeholders)]
    for src in sources:
        errors += quote_errors(src) + prose_errors(src, names)
    if errors:
        raise ValueError("Validation of selected sources failed:\n  " + "\n  ".join(errors))
    return Atlas(sources=sources, forms=forms)


def load_all(data_dir: Path = DATA) -> Atlas:
    """Load, validate and policy-check all sources; raise ValueError listing every problem."""
    forms = load_forms(data_dir / "forms.yaml")
    names = load_names(data_dir / "names.yaml")
    sources = sorted((load_source(p) for p in sorted((data_dir / "sources").glob("*.yaml"))), key=lambda s: (s.date, s.id))
    errors = cross_errors(sources, forms)
    for src in sources:
        errors += quote_errors(src) + prose_errors(src, names)
    if errors:
        raise ValueError("Atlas validation failed:\n  " + "\n  ".join(errors))
    return Atlas(sources=sources, forms=forms)
