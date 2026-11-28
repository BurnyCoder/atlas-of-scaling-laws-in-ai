# Planned runs (analysis matrix)

This project trains and runs **no models** and uses no GPU. A "run" here is a deterministic CPU job of the pipeline, `uv run atlas <command>`. The protocol is in [preregistration.md](preregistration.md).

| Run | Command | Input | Output | What differs | Status |
|---|---|---|---|---|---|
| R0 | `atlas build --offline` | `data/sources/*.yaml`, `data/forms.yaml`, committed verdicts | `web/public/data/atlas.json`, generated TS, README/paper tables | baseline export, no network | planned |
| R1 | `atlas verify` | each source URL (fetch chain) | `results/verification.json` | quote and constant verification; network | planned |
| R2 | `atlas verify --candidates` | `data/candidates.csv` | `results/candidates_check.json` | URL and metadata fact-check of all candidates | planned |
| A1a | `atlas derive metr` | METR `benchmark_results_1_1.yaml` | `results/a1_metr.json` | main window: from 2023 on, METR filters | planned |
| A1b | ″ | ″ | ″ | window from 2019 (all-time) | planned |
| A1c | ″ | ″ | ″ | window from 2024 | planned |
| A1d | ″ | ″ | ″ | frontier filter off (all models) | planned |
| A2 | `atlas derive epoch` | Epoch `notable_ai_models.csv` | `results/a2_epoch.json` | notable models from 2010, known compute | planned |
| A3 | `uv run pytest tests/test_consistency.py` | source YAML | pytest report | internal-consistency checks | planned |
| A4 | `atlas build` (exponent export) | source YAML | `atlas.json` exponents table | descriptive only | planned |
| F1 | `atlas export-figures` | built site (`?export=1` routes) | `reports/paper/figures/*.svg` | paper figures exported from the same charts as the site | planned |

**Fixed settings:**
- Bootstrap: 10,000 resamples, seed 20261128.
- 95% CIs for A1; 90% CIs for A2, to match Epoch's published interval.
- Days per month: 30.44.
- arXiv request delay: 3 s.
