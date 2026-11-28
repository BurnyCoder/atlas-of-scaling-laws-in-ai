# Changelog

All notable changes to the atlas (data and site) are recorded here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

## [Unreleased]

### Changed (after review 1)
- Every batch re-checked for meaning against its sources ([reports/reviews/](reports/reviews/)); corrections include Krajewski et al.'s parameter definition, many stated fit ranges, Kinetics' oracle bound and Aghajanyan et al.'s perplexity reading.
- Curves without a stated fitted range are dotted ("fitted range not stated"); the compute-optimal comparator marks where each fit's data ends.
- Exponent atlas panels are keyed by a declared `exponent_kind`.
- Badges say "found in source text"; short decimals need context like small whole numbers.
- A1/A2/A3 relabelled (computational reproduction, post-hoc variants, attribution to Besiroglu et al.); new A1 paired bootstrap, A2d frontier variant, DeepSeek and Jones checks, scripted review error rate.
- Deviations from the protocol recorded in the preregistration's addendum; dropped items in `data/screening.yaml`.

### Added
- Project scaffold: uv Python pipeline (`src/atlas`), Vite + TypeScript site (`web/`), licenses (MIT for code, CC BY 4.0 for data).
