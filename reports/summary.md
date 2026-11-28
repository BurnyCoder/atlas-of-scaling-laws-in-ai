# Summary

**Atlas of Scaling Laws in AI** · Libor "Burny" Burian · 2026-11-28 · [live site](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/) · [paper](paper.pdf)

**What:** a verified, interactive atlas of scaling laws in AI. It covers pretraining, architecture and efficiency, test-time compute, RL compute, agents and swarms, other modalities, macro trends, and critiques. Each law is redrawn from its published constants or data, and every quote and constant is checked against its source.

<!-- BEGIN atlas:atlas-counts -->
| Quantity | Count |
|---|---|
| Sources | 135 |
| Featured sources (full explorers) | 59 |
| Laws and measurements | 300 |
| Fitted constants and reported statistics | 1184 |
| Verbatim quotes | 226 |
| Functional forms (sympy) | 32 |
| Checked items with a passing verdict | 1646 / 1646 |
| of which found in the source text by the matcher (quotes verbatim or near; values written in the text) | 1516 |
| of which found by the matcher but weak (a common number with no describing words nearby) | 106 |
| of which checked by hand only (value in an equation image or figure) | 24 |
<!-- END atlas:atlas-counts -->

**How:** a pre-registered protocol and one YAML file per source, with explicit provenance for every number. A Python pipeline validates the files, generates code from sympy forms, verifies against the source texts (fetch fallback chain, verbatim quotes, numbers in context, arXiv metadata), runs the reproductions and exports the data. The site uses Vite, TypeScript and Plotly and is deployed to GitHub Pages; the dataset is on Hugging Face.

**Results:**
- A1 (METR doubling time): computationally reproduced. Post hoc, the March 2023 GPT-4 point lies far above the 2024-onward trend; an earlier "windows indistinguishable" claim came from a degenerate bootstrap and was withdrawn.
<!-- BEGIN atlas:a1-verdict -->
**Reproduced (computational).** Refit 128.7 days vs METR 128.7 days (METR 95% CI 104.4–158.0). A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.
<!-- END atlas:a1-verdict -->
- A2 (Epoch compute growth): reproduced for notable models. The post hoc frontier check, following Epoch's own selection, lands just below the published interval:
<!-- BEGIN atlas:a2-verdict -->
**Reproduced.** Refit ×3.79/year vs published ×4.1/year (90% CI 3.7–4.6). Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.
<!-- END atlas:a2-verdict -->
- A3 (consistency), see [experiments/a3-consistency](experiments/a3-consistency/experiment.md):
  - since audit 2, every check compares the rounding intervals of the printed values;
  - reproduces Besiroglu et al.'s points on Chinchilla's Approach 3 interval and on rounding, though their "approximately 70" tokens per parameter cannot be tied to a budget;
  - a Chinchilla Table 3 row that lies below the paper's own C/6ND range at printed values reaches it within rounding, so it is not a mismatch;
  - DeepSeek's allocation and Jones' trade-off pass (pre-registered);
  - Llama 3's printed allocation constants do not reproduce its own extrapolation, even within rounding;
  - Aghajanyan et al.'s printed constants are inconsistent under either reading. As losses, two exceed a uniform guess; as perplexities (which their Eq. 3 as printed implies), the code fit's floor is below one.

**Limitations:**
- Verification checks that a value appears somewhere in the source text, not what it means.
  - A negative control shows that a value shifted by one unit in its last digit is often also found, so exact digits rest on reviews.
  - Review 1 read a sample reported as random, but its ids were reconstructed afterwards.
  - Audit 2 then re-checked every source independently and found no wrong constant. It did find critical or major errors in setup, ranges or prose in a minority of data files, and errors in the analyses; all were fixed or resolved ([audit report](reviews/audit-2/audit-2.md)).
- Vendor-reported and figure-only evidence is a substantial minority of the test-time and agent evidence.
- A1 and A2 are computational reproductions with low-power criteria. Several variants and tests were added post hoc; see the [deviations addendum](preregistration.md#addendum-2026-11-28-deviations-from-this-protocol), including audit 2's D9–D14.
- The candidate list was already screened when it was committed, so the flow counts do not start from the records identified.
- Exponents from different setups are never pooled.
