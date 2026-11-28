/* AUTO-GENERATED from src/generated/atlas.schema.json (pydantic AtlasOut) by json-schema-to-typescript. Do not edit. */

export type Description = string;
export type Id = "pretraining" | "efficiency" | "test-time" | "rl" | "agents" | "modalities" | "macro" | "limits";
/**
 * Categorical palette slot, 1-8.
 */
export type Slot = number;
export type Title = string;
export type Categories = CategoryOut[];
export type Description1 = string;
/**
 * What the exponents mean: decay_reducible, decay_total, growth or inner.
 */
export type ExponentKind = string;
export type Id1 = string;
export type Inputs = string[];
export type Latex = string;
export type Name = string;
export type Output = string;
export type Params = string[];
export type Forms = FormOut[];
export type AtlasVersion = string;
export type BuildDate = string;
export type GitSha = string;
export type NLaws = number;
export type NPoints = number;
export type NQuotes = number;
export type NSources = number;
export type Chapter = "pretraining" | "efficiency" | "test-time" | "rl" | "agents" | "modalities" | "macro" | "limits";
/**
 * Qualified law ids 'source_id/law_id'; several are overlaid.
 *
 * @minItems 1
 */
export type Laws = [string, ...string[]];
/**
 * Why this matters (prose; numbers only via templates of the first source).
 */
export type Note = string;
/**
 * Tile title; defaults to the (first) law's name.
 */
export type Title1 = string;
export type Items = OverviewItem[];
/**
 * Curated overview page (data/overview.yaml).
 */
export type Overview = OverviewGroup[];
export type Accessed = string;
export type ArchiveUrl = string | null;
export type ArxivId = string | null;
export type ArxivVersion = number | null;
/**
 * @minItems 1
 */
export type Authors = [string, ...string[]];
export type Bibtex = string;
/**
 * First entry is the primary chapter.
 *
 * @minItems 1
 */
export type Categories1 = [
  "pretraining" | "efficiency" | "test-time" | "rl" | "agents" | "modalities" | "macro" | "limits",
  ...("pretraining" | "efficiency" | "test-time" | "rl" | "agents" | "modalities" | "macro" | "limits")[]
];
/**
 * @minItems 1
 */
export type Cites = [string, ...string[]];
export type Text = string;
export type Caveats = Caveat[];
export type ClaimStrength = "law" | "trend" | "observation";
export type Date = string;
export type Id2 = string;
export type Note1 = string;
export type Disputes = Dispute[];
export type Doi = string | null;
export type Expert = string;
export type Layman = string;
export type Id3 = string;
/**
 * Name of a function in atlas.datasets that returns the points.
 */
export type Extractor = string;
export type File = string;
export type FitMethod = string;
/**
 * Key into data/forms.yaml; None for point-only trends.
 */
export type Form = string | null;
export type Id4 = string;
export type Name1 = string;
export type Notes = string;
/**
 * Default slider value for inputs not on the x axis.
 */
export type Default = number | null;
/**
 * Range of the data the law was fitted on.
 */
export type FitRange = [number, number] | null;
export type Label = string;
/**
 * Display range only (not a claim of the source); used when no fit range is reported.
 */
export type PlotRange = [number, number] | null;
export type Scale = "log" | "linear";
/**
 * Name of the form input this axis feeds, if any.
 */
export type Symbol = string | null;
export type Unit = string;
export type Ci = [number, number] | null;
/**
 * URL fragment for deep links, e.g. '#S3.T2' in arXiv HTML.
 */
export type Anchor = string | null;
export type Kind =
  "abstract" | "section" | "equation" | "table" | "figure" | "caption" | "appendix" | "text" | "page" | "dataset";
export type Page = number | null;
/**
 * Human label, e.g. 'Eq. 10', 'Table 1', 'Sec. 3.3', 'Fig. 2 (left)'.
 */
export type Ref = string;
export type Date1 = string;
export type EvidenceUrl = string;
export type Note2 = string;
export type Note3 = string;
export type Se = number | null;
export type Value = number;
/**
 * Path of the digitize/*.yaml calibration that produced it.
 */
export type Digitize = string | null;
export type Label1 = string;
export type Provenance = "equation" | "table" | "text" | "dataset" | "digitized" | "schematic";
export type Series = string;
export type X = number;
/**
 * (low, high) absolute x interval.
 */
export type XErr = [number, number] | null;
export type Y = number;
/**
 * (low, high) absolute y interval.
 */
export type YErr = [number, number] | null;
export type Points = Point[];
export type ComputeUnit = string;
export type EvalSet = string;
export type FlopConvention = string;
export type LossKind = "reducible" | "total" | "not-applicable";
export type Metric = string;
export type MetricUnit = string;
export type Notes1 = string;
export type ParamDef = "non-embedding" | "total" | "active" | "not-applicable" | "unknown";
export type Tokenizer = string;
export type Summary = string;
export type Laws1 = Law[];
export type License =
  | "CC-BY-4.0"
  | "CC-BY-SA-4.0"
  | "CC-BY-NC-4.0"
  | "CC-BY-NC-SA-4.0"
  | "CC-BY-NC-ND-4.0"
  | "CC-BY-ND-4.0"
  | "CC0-1.0"
  | "arXiv-nonexclusive"
  | "all-rights-reserved"
  | "unknown";
/**
 * Explains a license that differs from what the page links (e.g. CC BY covers only the data).
 */
export type LicenseNote = string;
export type Org = string;
/**
 * Published after June 2026; verified by fetch only.
 */
export type PostCutoff = boolean;
/**
 * @minItems 1
 */
export type Quotes = [Quote, ...Quote[]];
export type Text1 = string;
export type Supersedes = string[];
export type Tier = "featured" | "catalog";
export type Title2 = string;
export type Type = "paper" | "blog" | "model-card" | "tech-report" | "dataset" | "dashboard";
export type Url = string;
export type VendorReported = boolean;
/**
 * Source text around a small whole number (evidence for weak matches).
 */
export type Context = string;
export type Method = string;
export type Status = "verbatim" | "near" | "found" | "weak" | "manual" | "fail" | "missing";
export type VerifiedAt = string;
export type Sources = SourceOut[];

/**
 * Root of web/public/data/atlas.json.
 */
export interface AtlasOut {
  categories: Categories;
  forms: Forms;
  meta: MetaOut;
  overview: Overview;
  sources: Sources;
}
/**
 * A chapter of the atlas.
 */
export interface CategoryOut {
  description: Description;
  id: Id;
  slot: Slot;
  title: Title;
}
/**
 * Form metadata for the site (the evaluator itself is generated TypeScript).
 */
export interface FormOut {
  description: Description1;
  exponent_kind: ExponentKind;
  exponents: Exponents;
  id: Id1;
  inputs: Inputs;
  latex: Latex;
  name: Name;
  output: Output;
  params: Params;
}
/**
 * Exponent param -> input it scales.
 */
export interface Exponents {
  [k: string]: string;
}
/**
 * Build metadata stamped into the site footer and the Hugging Face card.
 */
export interface MetaOut {
  atlas_version: AtlasVersion;
  build_date: BuildDate;
  git_sha: GitSha;
  n_laws: NLaws;
  n_points: NPoints;
  n_quotes: NQuotes;
  n_sources: NSources;
}
/**
 * Overview tiles of one chapter, in display order.
 */
export interface OverviewGroup {
  chapter: Chapter;
  items: Items;
}
/**
 * One tile of the overview page: a law, or several laws with the same axes drawn together.
 */
export interface OverviewItem {
  laws: Laws;
  note: Note;
  title: Title1;
}
/**
 * A source as exported to the site.
 */
export interface SourceOut {
  accessed: Accessed;
  archive_url: ArchiveUrl;
  arxiv_id: ArxivId;
  arxiv_version: ArxivVersion;
  authors: Authors;
  bibtex: Bibtex;
  categories: Categories1;
  caveats: Caveats;
  claim_strength: ClaimStrength;
  date: Date;
  disputes: Disputes;
  doi: Doi;
  explain: Explain;
  id: Id3;
  laws: Laws1;
  license: License;
  license_note: LicenseNote;
  org: Org;
  post_cutoff: PostCutoff;
  quotes: Quotes;
  supersedes: Supersedes;
  tier: Tier;
  title: Title2;
  type: Type;
  url: Url;
  vendor_reported: VendorReported;
  verification: Verification;
}
/**
 * A limitation or criticism, always attributed (source ids, or 'self' for the source itself).
 */
export interface Caveat {
  cites: Cites;
  text: Text;
}
/**
 * A link to another source that contradicts or corrects this one.
 */
export interface Dispute {
  id: Id2;
  note: Note1;
}
/**
 * Plain-language and expert explanations (prose: numbers only through templates).
 */
export interface Explain {
  expert: Expert;
  layman: Layman;
}
/**
 * One reported relationship: a fitted law, a measured trend or a quantitative observation.
 */
export interface Law {
  dataset: DatasetRef | null;
  fit_method: FitMethod;
  form: Form;
  id: Id4;
  name: Name1;
  notes: Notes;
  other_inputs: OtherInputs;
  params: Params1;
  points: Points;
  setup: Setup;
  stats: Stats;
  summary: Summary;
  x: Axis;
  y: Axis;
}
/**
 * Points computed at build time from a committed third-party dataset.
 */
export interface DatasetRef {
  extractor: Extractor;
  file: File;
  options: Options;
}
export interface Options {
  [k: string]: string | number | boolean;
}
export interface OtherInputs {
  [k: string]: Axis;
}
/**
 * An axis or slider: what is measured, in which unit, on which scale, over which fitted range.
 */
export interface Axis {
  default: Default;
  fit_range: FitRange;
  label: Label;
  plot_range: PlotRange;
  scale: Scale;
  symbol: Symbol;
  unit: Unit;
}
export interface Params1 {
  [k: string]: Param;
}
/**
 * A fitted constant exactly as reported, with its location and reported uncertainty.
 */
export interface Param {
  ci: Ci;
  locator: Locator;
  manual: ManualCheck | null;
  note: Note3;
  se: Se;
  value: Value;
}
/**
 * Where in the source a quote, constant or point is stated.
 */
export interface Locator {
  anchor: Anchor;
  kind: Kind;
  page: Page;
  ref: Ref;
}
/**
 * A documented human/agent check, used only when automatic verification cannot apply.
 */
export interface ManualCheck {
  date: Date1;
  evidence_url: EvidenceUrl;
  note: Note2;
}
/**
 * One plotted observation with explicit provenance.
 */
export interface Point {
  digitize: Digitize;
  label: Label1;
  locator: Locator;
  manual: ManualCheck | null;
  provenance: Provenance;
  series: Series;
  x: X;
  x_err: XErr;
  y: Y;
  y_err: YErr;
}
/**
 * Experimental setup needed to interpret a law (units, definitions, conventions).
 */
export interface Setup {
  compute_unit: ComputeUnit;
  eval_set: EvalSet;
  flop_convention: FlopConvention;
  loss_kind: LossKind;
  metric: Metric;
  metric_unit: MetricUnit;
  notes: Notes1;
  param_def: ParamDef;
  tokenizer: Tokenizer;
}
/**
 * Reported statistics that are not form constants (e.g. doubling time, R^2, percent gain).
 */
export interface Stats {
  [k: string]: Param;
}
/**
 * A short verbatim quotation (word limits depend on the source license).
 */
export interface Quote {
  locator: Locator;
  manual: ManualCheck | null;
  text: Text1;
}
/**
 * Keyed by item path, e.g. 'quotes.0' or 'laws.0.params.alpha'.
 */
export interface Verification {
  [k: string]: VerdictOut;
}
/**
 * Verification state of one checked item, as shown by the site's badges.
 */
export interface VerdictOut {
  context: Context;
  method: Method;
  status: Status;
  verified_at: VerifiedAt;
}
