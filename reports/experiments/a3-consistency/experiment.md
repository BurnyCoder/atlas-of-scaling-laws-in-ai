# A3: Internal-consistency checks of extracted constants

**Status:** continuous (runs in CI) · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive consistency` ([src/atlas/derive.py](../../../src/atlas/derive.py)) and [tests/test_consistency.py](../../../tests/test_consistency.py) · **Raw results:** [results/a3_consistency.json](../../../results/a3_consistency.json)

## Question
Do the constants transcribed into the atlas reproduce the derived quantities that each source states about itself? A transcription error in a constant usually breaks such a relationship. Rounding or inconsistency in the source shows up the same way.

## Method
Each check recomputes a quantity from the curated constants and compares it with a value the source states. Where that stated value is a number, it is also stored and verified in `data/sources/`. Each test docstring cites the claim. The tolerances (for example a window around "approximately 70") were chosen by the curator, not derived from the printed precision of each claim ([deviation D4](../../preregistration.md#addendum-2026-11-28-deviations-from-this-protocol)); they are written next to each assertion so readers can judge them. A mismatch is reported as a finding; the data are never adjusted to remove it.

**Pre-registered checks:** Chinchilla's a = β/(α+β); DeepSeek LLM's M_opt·D_opt = C; Llama 3's allocation at its flagship budget; Jones' train/test trade-off. The DeepSeek and Jones checks were added only after review 1 found them missing. **Post hoc:** the Table 3 vs 6ND check, tokens per parameter, ScaleRL's window sensitivity, the o1 calibration check and the plausibility of Chinchilla-form fits.

## Results
<!-- BEGIN atlas:a3-findings -->
| Check | Computed | Stated in the source |
|---|---|---|
| Chinchilla a = β/(α+β), printed (rounded) constants | 0.4516 | Table 2 prints 0.46 with interval 0.454–0.455, which excludes it |
| Chinchilla a = β/(α+β), unrounded constants | 0.4565 | Besiroglu et al.'s transcription (their Table 1): 0.454 |
| Replication a = β/(α+β) | 0.5126 | printed: 0.5126 |
| Tokens per parameter at Chinchilla budget: printed constants | 92.6 | replication paper: approximately 70 |
| Tokens per parameter at Chinchilla budget: unrounded constants | 59.1 | replication paper: approximately 70 |
| Tokens per parameter at Chinchilla budget: replication fit | 18.4 | replication paper: around 20 |
| ScaleRL asymptote spread across fit windows | 0.010 | stated margin ±0.02 |
| o1 highest digitized test-time point (%) | 74.88 | text: 74.0 |
| Llama 3 tokens at the flagship budget from the printed (alpha, A) | 1.05e+13 | stated extrapolation: 1.655e+13 |
| Chinchilla Table 3, C / 6ND for the 400M row | 1.000 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 1B row | 0.998 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 10B row | 1.000 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 67B row | 0.955 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 175B row | 0.991 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 280B row | 0.999 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 520B row | 0.999 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 1T row | 0.998 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, C / 6ND for the 10T row | 1.002 | paper's FLOP count / 6ND: 0.99-1.10 (Table A4) |
| DeepSeek LLM: product of the allocation prefactors (M_opt D_opt = C) | 1.0001 | Eq. 4 implies 1 |
| DeepSeek LLM: sum of the allocation exponents | 1.0000 | Eq. 4 implies 1 |
| Jones: test-compute cut per tenfold training, from the Fig. 9 slope | 15.8 | text: about 15 |

| Chinchilla-form fit | largest N fitted | largest D fitted | form value there | drawn as | verdict as drawn | verdict if read as a loss |
|---|---|---|---|---|---|---|
| aghajanyan2023/image-text | 6.7e+09 | 1e+11 | 64.28 | perplexity | plausible | implausible: above a uniform guess over 2^20 tokens even in bits |
| aghajanyan2023/image | 6.7e+09 | 1e+11 | 53.36 | perplexity | plausible | implausible: above a uniform guess over 2^20 tokens even in bits |
| aghajanyan2023/text | 6.7e+09 | 1e+11 | 18.37 | perplexity | plausible | plausible |
| aghajanyan2023/speech | 6.7e+09 | 1e+11 | 3.63 | perplexity | plausible | plausible |
| aghajanyan2023/speech-text | 6.7e+09 | 1e+11 | 3.36 | perplexity | plausible | plausible |
| krajewski2024/dense | 8.5e+07 | 6.6e+10 | 3.23 | loss | plausible | plausible |
| aghajanyan2023/molecules | 6.7e+09 | 1e+11 | 2.69 | perplexity | plausible | plausible |
| sardana2023/fit-le500 | 6e+09 | 1.23e+12 | 2.28 | loss | plausible | plausible |
| sardana2023/fit-le250 | 6e+09 | 6.15e+11 | 2.26 | loss | plausible | plausible |
| sardana2023/fit-le100 | 6e+09 | 2.46e+11 | 2.22 | loss | plausible | plausible |
| sardana2023/fit-all | 6e+09 | 1.51e+12 | 2.20 | loss | plausible | plausible |
| besiroglu2024/replication-fit | 1.6e+10 | 5e+11 | 2.06 | loss | plausible | plausible |
| hoffmann2022/parametric-loss | 1.6e+10 | 5e+11 | 2.05 | loss | plausible | plausible |
| besiroglu2024/hoffmann-unrounded | 1.6e+10 | 5e+11 | 2.02 | loss | plausible | plausible |
| cuervo2024/speech | 8.23e+08 | 8.5e+09 | 1.98 | loss | plausible | plausible |
| aghajanyan2023/code | 6.7e+09 | 1e+11 | 1.66 | perplexity | plausible | plausible |
<!-- END atlas:a3-findings -->

## Findings
1. **Chinchilla Approach 3 exponent: already known.** Hoffmann et al.'s Table 2 prints a point estimate for Approach 3 that lies outside its own printed interval. No recomputation is needed to see this. [Besiroglu et al. 2024](https://arxiv.org/abs/2404.10102) discuss the implausibly narrow interval and the effect of rounding (their §3.1–3.3). The value in the table's "printed" column for the unrounded constants is their transcription (their Table 1), not a Hoffmann value. The atlas reproduces their numbers; it does not add a new finding here.
2. **Chinchilla Table 3 and C = 6ND.** In the direction of the paper's Table A4 (its FLOP count divided by 6ND), every row lies inside the paper's stated range except the Gopher-sized budget, which lies below it. The paper notes that this budget is Rae et al.'s FLOP count and contrasts it with its own larger count of the same run (App. F). That difference in counting conventions is the likely cause.
3. **Tokens per parameter implied by the parametric fits: already known.**
   - The replication fit implies a ratio close to the "around 20" rule of thumb.
   - The original fit implies several times more, and the printed (rounded) constants give a higher ratio still. Besiroglu et al. report both effects.
   - The unrounded constants give a ratio below Besiroglu et al.'s "approximately 70". The atlas evaluates the ratio at Gopher's budget with C = 6ND; a different budget or FLOP convention would move it. The atlas has not resolved this gap.
4. **DeepSeek LLM (pre-registered).** The two allocation prefactors multiply to one and the exponents sum to one, within the four-decimal rounding of the printed constants, as M_opt·D_opt = C requires.
5. **Jones (pre-registered).** The slope of the fitted train/test trade-off implies a cut in test-time compute per tenfold increase in training compute close to the round value stated in the text.
6. **ScaleRL.** The asymptotes refitted over different windows stay within the paper's stated error margin.
7. **Plausibility of Chinchilla-form fits (post hoc).** Each fit with stated fitted ranges is evaluated, in raw parameter and token counts, at the largest model and data sizes it was fitted on. A fit is flagged if the predicted loss exceeds that of a uniform guess over 2^20 tokens, even reading the loss in bits, which is the most lenient reading. No tokenizer in these sources comes close to that size.
   - **Aghajanyan et al.: a perplexity, not a loss.** Read directly as losses, their image and image-text fits are flagged. Against the paper's own shared vocabulary (stated in Sec. 4.2), the re-check found the text fit impossible too. Their Eq. 3 fits the log-sum-exp of the three terms to the measured loss itself, whereas Hoffmann et al., whose procedure they say they follow, fit it to the log of the loss. As written, Eq. 3 makes the Chinchilla expression equal the exponential of the loss: the perplexity. Read that way, every fit implies a plausible loss. The atlas therefore draws these curves as perplexity, labelled as its own reading, and notes that the Table 1 caption calls them fits of the Chinchilla law. This is an inconsistency inside the source; the data are not adjusted.
   - All other fits pass. The bound is deliberately lenient, so passing it does not show a fit is plausible. A first version of this check flagged fits whose reducible loss exceeded the irreducible term. That heuristic also flagged Aghajanyan et al.'s text and code fits and Krajewski et al.'s dense baseline, whose predicted losses are of the size actually measured for small models, so it was replaced ([learnings](learnings.md)).
8. **Llama 3 (pre-registered).** The printed allocation constants, evaluated at the flagship budget, give considerably fewer training tokens than the extrapolation the paper states in the same section. The printed constants are probably rounded too coarsely, or refer to a different unit, to reproduce the paper's own prediction.
9. **o1 (post hoc).** The highest digitized test-time point agrees with the single-sample score stated in the post's text, within reading error. This independently checks the digitization calibration.

The checks run on every commit; see the CI workflow.
