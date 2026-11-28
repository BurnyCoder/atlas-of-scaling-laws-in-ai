# Learnings across the project

Per-analysis learnings are in each folder ([A1](a1-metr-reproduction/learnings.md), [A2](a2-epoch-reproduction/learnings.md), [A3](a3-consistency/learnings.md)). This file collects the project-wide ones: what was tried, what went wrong, and why the current design was chosen.

## From the literature review
- **No existing resource combined many laws with provenance.** Epoch AI's trends and 2023 review, METR's horizon page and Awesome-ScalingLaws each cover one slice; none redraws laws from their constants with per-number provenance. That set the goal: treat every number as data with a locator and a machine check.
- **Fitting choices change laws.** The Kaplan vs Chinchilla disagreement was resolved by setup differences ([Porian et al.](https://arxiv.org/abs/2406.19146), [Pearce & Song](https://arxiv.org/abs/2406.12907)), and Chinchilla's own constants were contested ([Besiroglu et al.](https://arxiv.org/abs/2404.10102)). So the atlas records the setup (parameter definition, FLOP convention, loss kind) next to each law, and never pools exponents.

## From errors and reviews
- **String matching verifies digits, not meaning.** All quotes and constants passed verification, yet the adversarial review found a featured law whose x-axis meant total rather than active parameters (Krajewski et al.). On the overview this reversed the paper's central result. Verification now says "found in source text" rather than "verified". Meaning is checked by sampled review, and the review's error rate is reported.
- **Do not draw what the source does not state.** Curves without a stated fitted range were drawn solid, which presented extrapolation as data. They are now dotted and labelled "fitted range not stated". The re-check agents also recorded the ranges many sources do state.
- **Declare, don't infer, what an exponent means.** The exponent atlas inferred decay vs growth from a short list of forms and filed loss-decay exponents under growth. Each form now declares its `exponent_kind`.
- **Heuristics need adversarial cases.** The first plausibility check (reducible loss above the floor) flagged a plausible fit as soon as one with a small floor was added. A bound from first principles (a model cannot do worse than a uniform guess over its vocabulary) replaced it. When that bound still flagged a source, its fitting equation, as printed, implied the constants describe perplexity, not loss (Aghajanyan et al., Eq. 3); audit 2 later found that reading breaks the code fit, so neither reading fits every printed constant.
- **Search before claiming novelty.** Two A3 "findings" were already in Besiroglu et al. The reports now attribute them.
- **Record negative results when they happen.** Items dropped during curation were not logged, so the screening record ([data/screening.yaml](../../data/screening.yaml)) had to be partly reconstructed from batch reports.

## From the independent audit (audit 2)
- **Pre-register the audit too.** The severity rubric and outcome measure were committed before any finding, so the census rate could not be tuned to look good or bad.
- **Ask what produces an interval's endpoints.** The A1 window test's lower bound was zero because about one resample in nine contained neither of the two models that distinguish the windows. A test that cannot reject is not evidence of no difference.
- **Implement the source's procedure, not a paraphrase of it.** Reading Epoch's notebook (full-history ranking, same-date pooling, two outliers dropped) and METR's code (SOTA recomputed inside each window) changed one verdict and one fit.
- **Follow your own protocol to the letter.** The protocol asked for agreement "within rounding", but the tests compared printed values. Comparing rounding intervals removed one reported mismatch and strengthened another.
- **Every verification method needs a negative control.** Shifting found constants by one unit in their last digit showed how often a wrong value would still pass. That changed how the README describes verification.
- **Most errors were in words, not numbers.** The audit found no wrong constant. Its findings were in setup fields, fitted ranges, attributions and prose that overclaimed, which string matching cannot see.
- **A census beats a reconstructed sample.** Review 1's sample ids were reconstructed after the fact, so its randomness could not be checked. Checking every source removes the sampling question, though not the auditor's own misses.

## From tooling
- **Shell heredocs mangle escapes.** Writing Python through bash heredocs turned `\n` inside string literals into real newlines several times. Edits are now made with the file-edit tool or with patch scripts written as files.
- **sympy's built-in symbols collide with law constants** (E is Euler's number and N is a function). Every form declares an explicit symbol table.
- **YAML 1.1 reads `1e9` as a string.** A YAML 1.2 float resolver is used.
- **Lazy-loaded charts break headless figure export.** The export script scrolls each chart into view before capturing it.
