# Summary

**Atlas of Scaling Laws in AI** · Libor "Burny" Burian · 2026-11-28 · [live site](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/) · [paper](paper.pdf)

**What:** a verified, interactive atlas of scaling laws in AI. It covers pretraining, architecture and efficiency, test-time compute, RL compute, agents and swarms, other modalities, macro trends, and critiques. Each law is redrawn from its published constants or data, and every quote and constant is checked against its source.

<!-- BEGIN atlas:atlas-counts -->
| Quantity | Count |
|---|---|
| Sources | 135 |
| Featured sources (full explorers) | 59 |
| Laws and measurements | 297 |
| Fitted constants and reported statistics | 1160 |
| Verbatim quotes | 225 |
| Functional forms (sympy) | 32 |
| Checked items passing verification | 1587 / 1587 |
<!-- END atlas:atlas-counts -->

**How:** a pre-registered protocol and one YAML file per source, with explicit provenance for every number. A Python pipeline validates the files, generates code from sympy forms, verifies against the source texts (fetch fallback chain, verbatim quotes, numbers in context, arXiv metadata), runs the reproductions and exports the data. The site uses Vite, TypeScript and Plotly and is deployed to GitHub Pages; the dataset is on Hugging Face.

**Results:**
- A1 (METR doubling time):
<!-- BEGIN atlas:a1-verdict -->
**Reproduced.** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models using only per-model estimates.
<!-- END atlas:a1-verdict -->
- A2 (Epoch compute growth):
<!-- BEGIN atlas:a2-verdict -->
**Reproduced.** Refit ×3.79/year vs published ×4.1/year (90% CI 3.7–4.6). Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.
<!-- END atlas:a2-verdict -->
- A3 (consistency):
  - Chinchilla's Approach 3 interval vs its unrounded constants
  - one Table 3 row vs 6ND
  - tokens per parameter that depend on rounding
  - Llama 3's printed allocation constants vs its own extrapolation
  - implausible absolute losses in four of Aghajanyan et al.'s fits

  See [experiments/a3-consistency](experiments/a3-consistency/experiment.md).

**Limitations:**
- Verification checks text, not meaning; an independent review checked a random sample for meaning.
- Vendor-reported and figure-only evidence dominates test-time and agent scaling.
- Exponents from different setups are never pooled.
