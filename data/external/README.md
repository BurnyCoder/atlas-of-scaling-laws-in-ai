# External datasets

These third-party files are committed byte-for-byte as downloaded (`.gitattributes` marks them `-text`, so line endings are never rewritten). That lets the analyses be reproduced against the exact data. Both providers license the data under CC BY 4.0, which permits redistribution with attribution.

| File | Source URL | Downloaded | sha256 | License | Attribution |
|---|---|---|---|---|---|
| `metr/benchmark_results_1_1.yaml` | https://metr.org/assets/benchmark_results_1_1.yaml | 2026-11-28 | `aae31902b0519a4da73e16643915e5e8aca13cd3315c3aac893ce3d6dfe92ad9` | CC BY 4.0 ([metr.org/time-horizons](https://metr.org/time-horizons/)) | METR, "Task-Completion Time Horizons of Frontier AI Models" |
| `epoch/notable_ai_models.csv` | https://epoch.ai/data/notable_ai_models.csv | 2026-11-28 | `18edeb157374fdea1bf54d84facdde404286d349a736d400db7f09a93e9fa5de` | CC BY 4.0 ([epoch.ai/data/ai-models](https://epoch.ai/data/ai-models)) | Epoch AI, "Data on AI Models" |
| `epoch/ml_hardware.csv` | https://epoch.ai/data/ml_hardware.csv | 2026-11-28 | `68768b8085e9681d3e71c12845f083a81a247f036beae6e310d5e97cc83d7dff` | CC BY 4.0 ([epoch.ai/data/machine-learning-hardware](https://epoch.ai/data/machine-learning-hardware)) | Epoch AI, "Data on Machine Learning Hardware" |

**Updates.** Both files are revised over time. Epoch adds models and METR re-runs evaluations. To update, download the file again, record the new date and sha256 here, and re-run `uv run atlas build`. The refits in `results/` will change accordingly.
