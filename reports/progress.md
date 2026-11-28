# Progress

## 2026-11-28, afternoon: content complete, overview page live

**Done**
- **Protocol:** [preregistration.md](preregistration.md) and [planned-runs.md](planned-runs.md), committed before any extraction.
- **Pipeline:**
  - schema and curation policy
  - sympy forms codegen
  - fetch fallback chain and verification of quotes, constants, tabulated values and arXiv metadata
  - digitizer
  - export, static pages, figures, paper build and Hugging Face export
- **Content:** six parallel curation batches. Every candidate from the seed search was curated and verified against its source, with zero failing items; values that could not be verified were left out of the entries. The counts are generated:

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

- **Analyses:**
  - A1 is a computational reproduction of METR's doubling time. Window dependence is not established: the paired-bootstrap interval for the difference includes zero.
  - A2 reproduces Epoch's compute growth within the published interval, and (post hoc) its frontier estimate with Epoch's running-top-ten definition.
  - A3 reproduces Besiroglu et al.'s Chinchilla points and passes the pre-registered DeepSeek and Jones checks. It reports a Table 3 row outside the paper's C/6ND range (a FLOP-counting convention), Llama 3's constants vs its own extrapolation, and that Aghajanyan et al.'s constants describe perplexity rather than loss (their Eq. 3).
  - See [experiments/](experiments/).
- **Website:**
  - atlas map
  - overview page (all key laws as interactive tiles)
  - chapters and source pages with law explorers
  - five tools
  - disagreements, sources table, methodology, glossary
  - deployed via GitHub Pages; the browser smoke test covers every route
- **Reviews:** [literature-review.md](literature-review.md) and [state-of-the-art-review.md](state-of-the-art-review.md).

**Order change against the plan:** the literature reviews were written after curation rather than before it. The curation agents fact-checked every candidate as they extracted it, which was the purpose of the planned standalone check.

**Now:** the README and docs pull request.

**Remaining:**
- cross-batch caveats and disputes suggested by the batch agents
- the small-number evidence rule
- the adversarial (NeurIPS-style) review and its fixes
- paper.pdf and summary.md
- the Hugging Face dataset and collection
- the final fact-check and compliance check

**Share done:** about 75%. **Estimated remaining:** two to three hours of agent time.

**Positive results:** two pre-registered reproductions succeeded. Every curated item passes verification.

**Negative results and caveats:**
- Several published constant sets are internally inconsistent or implausible (A3).
- Many test-time and agent results are vendor-reported and figure-only.
- METR's doubling time depends strongly on the fit window.
