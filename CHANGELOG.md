# Changelog

All notable changes to the atlas (data and site) are recorded here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

## [Unreleased]

### Changed (audit 2)
- Verification badges and the home-page tile count only items the script found (`verbatim`, `near`, `found`) as found; `weak` and `manual` verdicts are counted and labelled separately. The methodology page, the dataset card and the docs say that `found` means "written somewhere in the source text", not "at the locator".
- The site and the dataset card no longer present review 1's sample as verifiably random: its ids were reconstructed after the fact.
- Exponent atlas: growth panels whose unit is only "relative to reference" are keyed by the quantity's label, so optimal model size, optimal data and ratios are no longer pooled in one panel; perplexity fits get their own decay panels.
- Overview tiles whose curves plot different quantities in the same unit label the y axis by the unit only.
- Analyses: A1's degenerate paired bootstrap is replaced by Chow's predictive-failure test, and SOTA is recomputed inside each window as in METR's code. A2's frontier check follows Epoch's notebook (A2e). A3 compares rounding intervals. A new negative control measures what a `found` verdict is worth (`atlas derive control`), and `atlas derive audit2` counts the audit's census.
- Verifier: a common number with a manual note but no describing words nearby is `manual`, not `found`.
- Source entries corrected in setup fields, fitted ranges, attributions and prose across all chapters; no constant value was wrong. Candidate-list metadata corrected and survey notes annotated ([reports/reviews/audit-2/](reports/reviews/audit-2/)).

### Changed (after review 1)
- Every batch re-checked for meaning against its sources ([reports/reviews/](reports/reviews/)); corrections include Krajewski et al.'s parameter definition, many stated fit ranges, Kinetics' oracle bound and Aghajanyan et al.'s perplexity reading.
- Curves without a stated fitted range are dotted ("fitted range not stated"); the compute-optimal comparator marks where each fit's data ends.
- Exponent atlas panels are keyed by a declared `exponent_kind`.
- Badges say "found in source text"; short decimals need context like small whole numbers.
- A1/A2/A3 relabelled (computational reproduction, post-hoc variants, attribution to Besiroglu et al.); new A1 paired bootstrap, A2d frontier variant, DeepSeek and Jones checks, scripted review error rate.
- Deviations from the protocol recorded in the preregistration's addendum; dropped items in `data/screening.yaml`.

### Added
- Project scaffold: uv Python pipeline (`src/atlas`), Vite + TypeScript site (`web/`), licenses (MIT for code, CC BY 4.0 for data).
