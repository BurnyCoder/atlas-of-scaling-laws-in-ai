# Summary

**Atlas of Scaling Laws in AI** · Libor "Burny" Burian · 2026-11-28 · [live site](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/) · [paper](paper.pdf)

**What:** a verified, interactive atlas of scaling laws in AI. It covers pretraining, architecture and efficiency, test-time compute, RL compute, agents and swarms, other modalities, macro trends, and critiques. Each law is redrawn from its published constants or data, and every quote and constant is checked against its source.

<!-- BEGIN atlas:atlas-counts -->
| Quantity | Count |
|---|---|
| Sources | 135 |
| Featured sources (full explorers) | 59 |
| Laws and measurements | 299 |
| Fitted constants and reported statistics | 1177 |
| Verbatim quotes | 226 |
| Functional forms (sympy) | 32 |
| Checked items passing verification | 1630 / 1630 |
<!-- END atlas:atlas-counts -->

**How:** a pre-registered protocol and one YAML file per source, with explicit provenance for every number. A Python pipeline validates the files, generates code from sympy forms, verifies against the source texts (fetch fallback chain, verbatim quotes, numbers in context, arXiv metadata), runs the reproductions and exports the data. The site uses Vite, TypeScript and Plotly and is deployed to GitHub Pages; the dataset is on Hugging Face.

**Results:**
- A1 (METR doubling time):
<!-- BEGIN atlas:a1-verdict -->
**Reproduced (computational).** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.
<!-- END atlas:a1-verdict -->
- A2 (Epoch compute growth):
<!-- BEGIN atlas:a2-verdict -->
**Reproduced.** Refit ×3.79/year vs published ×4.1/year (90% CI 3.7–4.6). Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.
<!-- END atlas:a2-verdict -->
- A3 (consistency), see [experiments/a3-consistency](experiments/a3-consistency/experiment.md):
  - reproduces Besiroglu et al.'s points on Chinchilla's Approach 3 interval and on rounding;
  - one Table 3 row lies outside the paper's own C/6ND range, explained by a FLOP-counting convention;
  - DeepSeek's allocation and Jones' trade-off pass (pre-registered);
  - Llama 3's printed allocation constants do not reproduce its own extrapolation;
  - Aghajanyan et al.'s constants describe perplexity, not loss, as their Eq. 3 implies; read as losses, two of them would be impossible.

**Limitations:**
- Verification checks that a value appears in the source text, not what it means. An adversarial review read a random sample for meaning and found critical or major errors in a minority of sampled sources. They were fixed, and every batch was re-checked.
- Vendor-reported and figure-only evidence is a substantial minority of the test-time and agent evidence.
- A1 and A2 are computational reproductions with low-power criteria. Several variants were added post hoc; see the [deviations addendum](preregistration.md#addendum-2026-11-28-deviations-from-this-protocol).
- Exponents from different setups are never pooled.
