# Planned runs (analysis matrix)

This project trains and runs **no models** and uses no GPU. A "run" here is a deterministic CPU job of the pipeline, `uv run atlas <command>`. The protocol is in [preregistration.md](preregistration.md).

| Run | Command | Input | Output | What differs | Status |
|---|---|---|---|---|---|
| R0 | `atlas build --strict` | `data/sources/*.yaml`, `data/forms.yaml`, committed verdicts | `web/public/data/atlas.json`, generated TS, static pages | baseline export, no network (the planned `--offline` flag became the default; `--strict` fails on stale verdicts) | done, runs in CI |
| R1 | `atlas verify` | each source URL (fetch chain) | `results/verification.json` | quote and constant verification; network | done (all sources, after the re-check) |
| R2 | `atlas verify --candidates` | `data/candidates.csv` | `results/candidates_check.json` | URL and metadata fact-check of all candidates | not run (deviation D6): every included source is verified by R1 |
| A1a | `atlas derive metr` | METR `benchmark_results_1_1.yaml` | `results/a1_metr.json` | main window: from 2023 on, METR filters | done |
| A1b | ″ | ″ | ″ | window from 2019 (all-time) | done, as METR's all-time window (deviation D2) |
| A1c | ″ | ″ | ″ | window from 2024 | done |
| A1d | ″ | ″ | ″ | frontier filter off (all models) | done |
| A2 | `atlas derive epoch` | Epoch `notable_ai_models.csv` | `results/a2_epoch.json` | notable models from 2010, known compute | done; post-hoc variants A2b–A2d added (deviation D3) |
| A3 | `uv run pytest tests/test_consistency.py` | source YAML | pytest report | internal-consistency checks | done, runs in CI; DeepSeek and Jones checks added after review (deviation D4) |
| A4 | `atlas build` (exponent export) | source YAML, `exponent_kind` per form | site exponent atlas | descriptive only | done; panels re-keyed after review (deviation D5) |
| F1 | `atlas figures` | built site | `reports/paper/figures/*.svg`, `docs/images/*.png` | paper figures exported from the same charts as the site | done |

| A1w | `atlas derive metr` | ″ | `results/a1_metr.json` (`window_difference`) | paired bootstrap of the 2023 vs 2024 window difference | done (post hoc) |
| R1r | `atlas derive review` | `reports/reviews/review-1-*.json` | `results/r1_review.json` | error rate of the review sample, Wilson intervals | done (added after review) |

**Fixed settings:**
- Bootstrap: 10,000 resamples, seed 20261128.
- 95% CIs for A1; 90% CIs for A2, to match Epoch's published interval.
- Days per month: 30.44.
- arXiv request delay: 3 s.
