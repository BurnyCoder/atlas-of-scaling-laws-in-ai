"""Data model of the atlas (pydantic v2), the single definition of every field.

Global context: each file in data/sources/ is validated against `Source`. The exported website
data (web/public/data/atlas.json) is validated against `AtlasOut`. Its JSON Schema generates the
TypeScript types in web/src/generated/types.ts (json-schema-to-typescript), so the Python pipeline
and the site cannot disagree about field names. Field meanings follow reports/preregistration.md §4.
pydantic docs: https://docs.pydantic.dev/latest/concepts/models/
"""

from __future__ import annotations

import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# The eight chapters of the atlas; one categorical palette slot each (dataviz skill: max 8 hues).
Category = Literal["pretraining", "efficiency", "test-time", "rl", "agents", "modalities", "macro", "limits"]
CATEGORY_TITLES: dict[str, str] = {
    "pretraining": "Pretraining",
    "efficiency": "Architecture & efficiency",
    "test-time": "Test-time compute",
    "rl": "RL compute",
    "agents": "Agents & swarms",
    "modalities": "Other modalities & domains",
    "macro": "Macro trends",
    "limits": "Limits, critiques & safety",
}

CATEGORY_DESCRIPTIONS: dict[str, str] = {
    "pretraining": "How loss falls as models, datasets and training compute grow, and how to split a fixed training budget between model size and data.",
    "efficiency": "How architecture and training choices change the returns to scale: mixtures of experts, numerical precision, distillation, repeated data, transfer and fine-tuning.",
    "test-time": "How accuracy grows when a trained model spends more compute at answer time: longer reasoning, more samples, voting, search and verification.",
    "rl": "How capability grows with reinforcement-learning compute after pretraining, where curves tend to saturate, and how the gains compare with other ways of spending compute.",
    "agents": "How performance changes with the number of cooperating agents, their organisation, the tokens they spend and the length of tasks they can complete.",
    "modalities": "Scaling laws beyond text: images, contrastive image-text models, speech, mixed modalities, diffusion, robotics, recommendation, proteins, weather and translation.",
    "macro": "Field-wide trends over calendar time: training compute, algorithmic efficiency, hardware, prices, capability density and the length of tasks agents complete.",
    "limits": "Where scaling laws break, mislead or carry risks: emergence and its critics, broken power laws, unreliable downstream predictions, unlabelled charts, reward over-optimization.",
}

SourceType = Literal["paper", "blog", "model-card", "tech-report", "dataset", "dashboard"]
Tier = Literal["featured", "catalog"]
ClaimStrength = Literal["law", "trend", "observation"]
Provenance = Literal["equation", "table", "text", "dataset", "digitized", "schematic"]
LocatorKind = Literal[
    "abstract", "section", "equation", "table", "figure", "caption", "appendix", "text", "page", "dataset"
]
License = Literal[
    "CC-BY-4.0",
    "CC-BY-SA-4.0",
    "CC-BY-NC-4.0",
    "CC-BY-NC-SA-4.0",
    "CC-BY-NC-ND-4.0",
    "CC-BY-ND-4.0",
    "CC0-1.0",
    "arXiv-nonexclusive",
    "all-rights-reserved",
    "unknown",
]
# Licenses that permit longer verbatim reuse with attribution (protocol §4 quote policy).
# No-derivatives licenses are excluded to stay conservative.
OPEN_QUOTE_LICENSES = {"CC-BY-4.0", "CC-BY-SA-4.0", "CC-BY-NC-4.0", "CC-BY-NC-SA-4.0", "CC0-1.0"}


class _Strict(BaseModel):
    """Base model that rejects unknown keys, so a typo in a YAML field name is an error."""

    # Defaults are always serialized, so the exported JSON Schema marks them required and the
    # generated TypeScript types need no optional-field handling.
    model_config = ConfigDict(extra="forbid", json_schema_serialization_defaults_required=True)


class Locator(_Strict):
    """Where in the source a quote, constant or point is stated."""

    kind: LocatorKind
    ref: str = Field("", description="Human label, e.g. 'Eq. 10', 'Table 1', 'Sec. 3.3', 'Fig. 2 (left)'.")
    page: int | None = None
    anchor: str | None = Field(None, description="URL fragment for deep links, e.g. '#S3.T2' in arXiv HTML.")


class ManualCheck(_Strict):
    """A documented human/agent check, used only when automatic verification cannot apply."""

    date: dt.date
    evidence_url: str
    note: str


class Quote(_Strict):
    """A short verbatim quotation (word limits depend on the source license)."""

    text: str
    locator: Locator
    manual: ManualCheck | None = None


class Param(_Strict):
    """A fitted constant exactly as reported, with its location and reported uncertainty."""

    value: float
    locator: Locator
    se: float | None = None
    ci: tuple[float, float] | None = None
    note: str = ""
    manual: ManualCheck | None = None


class Axis(_Strict):
    """An axis or slider: what is measured, in which unit, on which scale, over which fitted range."""

    label: str
    symbol: str | None = Field(None, description="Name of the form input this axis feeds, if any.")
    unit: str = ""
    scale: Literal["log", "linear"] = "log"
    fit_range: tuple[float, float] | None = Field(None, description="Range of the data the law was fitted on.")
    plot_range: tuple[float, float] | None = Field(
        None, description="Display range only (not a claim of the source); used when no fit range is reported."
    )
    default: float | None = Field(None, description="Default slider value for inputs not on the x axis.")


class Setup(_Strict):
    """Experimental setup needed to interpret a law (units, definitions, conventions)."""

    metric: str
    metric_unit: str = ""
    eval_set: str = ""
    tokenizer: str = ""
    param_def: Literal["non-embedding", "total", "active", "not-applicable", "unknown"] = "not-applicable"
    compute_unit: str = ""
    flop_convention: str = ""
    loss_kind: Literal["reducible", "total", "not-applicable"] = "not-applicable"
    notes: str = ""


class Point(_Strict):
    """One plotted observation with explicit provenance."""

    x: float
    y: float
    x_err: tuple[float, float] | None = Field(None, description="(low, high) absolute x interval.")
    y_err: tuple[float, float] | None = Field(None, description="(low, high) absolute y interval.")
    label: str = ""
    series: str = ""
    provenance: Provenance
    locator: Locator
    digitize: str | None = Field(None, description="Path of the digitize/*.yaml calibration that produced it.")
    manual: ManualCheck | None = None


class DatasetRef(_Strict):
    """Points computed at build time from a committed third-party dataset."""

    file: str
    extractor: str = Field(description="Name of a function in atlas.datasets that returns the points.")
    options: dict[str, str | float | int | bool] = Field(default_factory=dict)


class Law(_Strict):
    """One reported relationship: a fitted law, a measured trend or a quantitative observation."""

    id: str
    name: str
    summary: str
    form: str | None = Field(None, description="Key into data/forms.yaml; None for point-only trends.")
    params: dict[str, Param] = Field(default_factory=dict)
    stats: dict[str, Param] = Field(
        default_factory=dict,
        description="Reported statistics that are not form constants (e.g. doubling time, R^2, percent gain).",
    )
    x: Axis
    y: Axis
    other_inputs: dict[str, Axis] = Field(default_factory=dict)
    setup: Setup
    fit_method: str = ""
    points: list[Point] = Field(default_factory=list)
    dataset: DatasetRef | None = None
    notes: str = ""


class Caveat(_Strict):
    """A limitation or criticism, always attributed (source ids, or 'self' for the source itself)."""

    text: str
    cites: list[str] = Field(min_length=1)


class Dispute(_Strict):
    """A link to another source that contradicts or corrects this one."""

    id: str
    note: str


class Explain(_Strict):
    """Plain-language and expert explanations (prose: numbers only through templates)."""

    layman: str
    expert: str


class Source(_Strict):
    """One included source: a paper, blog post, model release, report or dataset."""

    id: str
    title: str
    authors: list[str] = Field(min_length=1)
    org: str
    date: dt.date
    type: SourceType
    url: str
    arxiv_id: str | None = None
    arxiv_version: int | None = None
    doi: str | None = None
    archive_url: str | None = None
    accessed: dt.date
    license: License
    license_note: str = Field("", description="Explains a license that differs from what the page links (e.g. CC BY covers only the data).")
    tier: Tier
    categories: list[Category] = Field(min_length=1, description="First entry is the primary chapter.")
    claim_strength: ClaimStrength
    vendor_reported: bool = False
    supersedes: list[str] = Field(default_factory=list)
    disputes: list[Dispute] = Field(default_factory=list)
    quotes: list[Quote] = Field(min_length=1)
    laws: list[Law] = Field(default_factory=list)
    caveats: list[Caveat] = Field(default_factory=list)
    explain: Explain


# ---------------------------------------------------------------------------------------------
# Export model: what the website reads. Same content with templates resolved and derived fields.
# ---------------------------------------------------------------------------------------------


class VerdictOut(_Strict):
    """Verification state of one checked item, as shown by the site's badges."""

    status: Literal["verbatim", "near", "found", "weak", "manual", "fail", "missing"]
    method: str = ""
    verified_at: str = ""
    context: str = Field("", description="Source text around a small whole number (evidence for weak matches).")


class SourceOut(Source):
    """A source as exported to the site."""

    bibtex: str
    post_cutoff: bool = Field(description="Published after June 2026; verified by fetch only.")
    verification: dict[str, VerdictOut] = Field(
        default_factory=dict, description="Keyed by item path, e.g. 'quotes.0' or 'laws.0.params.alpha'."
    )


class FormOut(_Strict):
    """Form metadata for the site (the evaluator itself is generated TypeScript)."""

    id: str
    name: str
    description: str
    inputs: list[str]
    params: list[str]
    output: str
    latex: str
    exponents: dict[str, str] = Field(default_factory=dict, description="Exponent param -> input it scales.")
    exponent_kind: str = Field("", description="What the exponents mean: decay_reducible, decay_total, growth or inner.")


class CategoryOut(_Strict):
    """A chapter of the atlas."""

    id: Category
    title: str
    description: str
    slot: int = Field(description="Categorical palette slot, 1-8.")


class MetaOut(_Strict):
    """Build metadata stamped into the site footer and the Hugging Face card."""

    atlas_version: str
    git_sha: str
    build_date: str
    n_sources: int
    n_laws: int
    n_quotes: int
    n_points: int


class OverviewItem(_Strict):
    """One tile of the overview page: a law, or several laws with the same axes drawn together."""

    title: str = Field("", description="Tile title; defaults to the (first) law's name.")
    laws: list[str] = Field(min_length=1, description="Qualified law ids 'source_id/law_id'; several are overlaid.")
    note: str = Field("", description="Why this matters (prose; numbers only via templates of the first source).")


class OverviewGroup(_Strict):
    """Overview tiles of one chapter, in display order."""

    chapter: Category
    items: list[OverviewItem]


class AtlasOut(_Strict):
    """Root of web/public/data/atlas.json."""

    meta: MetaOut
    categories: list[CategoryOut]
    forms: list[FormOut]
    sources: list[SourceOut]
    overview: list[OverviewGroup] = Field(default_factory=list, description="Curated overview page (data/overview.yaml).")
