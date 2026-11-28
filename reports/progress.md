# Progress

## 2026-11-28, evening: independent audit (audit 2) complete

**Done**
- **Protocol first.** The audit protocol ([reviews/audit-2/protocol.md](reviews/audit-2/protocol.md)) was committed before any finding.
- **Every source re-checked.** Ten parallel AI agents re-read all 135 sources and the reviews, bibliography, site text, forms and docs against the source texts, without reading earlier reviews. Their evidence quotes were matched automatically against the cached texts, and a seeded 20% sample of their fixes was re-read by the lead auditor.
- **Analyses corrected:**
  - A1: the window test was replaced (the paired bootstrap was degenerate), and SOTA is now recomputed inside each window as in METR's code.
  - A2: the frontier selection now follows Epoch's notebook.
  - A3: every check now compares rounding intervals.
  - A new negative control measures what a "found" verdict is worth.
- **Records updated.** All prose and reports were corrected, and the preregistration addendum gained D9–D14.
- **Results:** the census table and the control table are in the [README methodology](../README.md#methodology); the full report is [reviews/audit-2/audit-2.md](reviews/audit-2/audit-2.md).

**Not done**
- New extractions the audit identified but did not add: Zhang et al.'s Table 4 and the GPT-5 post's charts (README to-do).
- A human expert review of the featured entries.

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
| Laws and measurements | 300 |
| Fitted constants and reported statistics | 1184 |
| Verbatim quotes | 226 |
| Functional forms (sympy) | 32 |
| Checked items with a passing verdict | 1646 / 1646 |
| of which found in the source text by the matcher (quotes verbatim or near; values written in the text) | 1516 |
| of which found by the matcher but weak (a common number with no describing words nearby) | 106 |
| of which checked by hand only (value in an equation image or figure) | 24 |
<!-- END atlas:atlas-counts -->

- **Analyses:**
  - A1 is a computational reproduction of METR's doubling time. *(Superseded by audit 2: the window comparison below was degenerate; see the evening entry.)* Window dependence is not established: the paired-bootstrap interval for the difference includes zero.
  - A2 reproduces Epoch's compute growth within the published interval, and (post hoc) its frontier estimate with Epoch's running-top-ten definition. *(Audit 2: with Epoch's notebook procedure the frontier check lands just below the interval.)*
  - A3 reproduces Besiroglu et al.'s Chinchilla points and passes the pre-registered DeepSeek and Jones checks. It reports a Table 3 row outside the paper's C/6ND range (a FLOP-counting convention), Llama 3's constants vs its own extrapolation, and that Aghajanyan et al.'s constants describe perplexity rather than loss (their Eq. 3). *(Audit 2: within rounding the Table 3 row is not a mismatch; Llama 3's is beyond rounding; Aghajanyan's constants are inconsistent under either reading.)*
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

**Done since the last update (2026-11-28):**
- Paper (`reports/paper.pdf`) and `reports/summary.md`.
- Adversarial NeurIPS-style review ([reviews/review-1.md](reviews/review-1.md)).
- Full meaning re-check of every batch ([reviews/](reviews/)); point-by-point [response](reviews/review-1-response.md).
- Site fixes: dotted curves where no fit range is stated, comparator extrapolation marking, declared exponent kinds, "found in source text" badges.
- Stricter context rule for short decimals.
- Revised analyses: A1 paired window test, A2 frontier variant, A3 DeepSeek and Jones checks and the perplexity reading of Aghajanyan et al., scripted review error rate.
- Deviations addendum to the preregistration; screening record.
- Hugging Face dataset ([BurnyCoder/atlas-of-scaling-laws-in-ai](https://huggingface.co/datasets/BurnyCoder/atlas-of-scaling-laws-in-ai)) in the collection [Atlas of Scaling Laws in AI](https://huggingface.co/collections/BurnyCoder/atlas-of-scaling-laws-in-ai-6b0ab50573427605f5b09b85).

**Now:** merging the review pull request and the final compliance check.

**Remaining (follow-ups, see the README's to-do list):**
- locator-scoped matching of constants;
- a second review on a fresh sample;
- a machine-checked comparability tag for overview overlays.

**Share done:** about 95% of the plan.

**Positive results:**
- Two pre-registered computational reproductions agree with METR's and Epoch AI's published estimates.
- Every curated item passes verification after the re-check.

**Negative results and caveats:**
- The review found meaning errors that string matching cannot catch (see its error rate). Every batch was re-checked as a result.
- Several published constant sets are internally inconsistent (A3: a Chinchilla Table 3 row; Llama 3's constants vs its own extrapolation; Aghajanyan et al.'s Eq. 3 vs its Table 1 caption).
- Vendor-reported and figure-only evidence is a substantial minority of the test-time and agent evidence.
- Window dependence of METR's doubling time is not established: the paired-bootstrap interval includes zero.
