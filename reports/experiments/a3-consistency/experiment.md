# A3: Internal-consistency checks of extracted constants

**Status:** continuous (runs in CI) · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive consistency` ([src/atlas/derive.py](../../../src/atlas/derive.py)) and [tests/test_consistency.py](../../../tests/test_consistency.py) · **Raw results:** [results/a3_consistency.json](../../../results/a3_consistency.json)

## Question
Do the constants transcribed into the atlas reproduce the derived quantities that each source states about itself? A transcription error in a constant usually breaks such a relationship. Rounding or inconsistency in the source shows up the same way.

## Method
Each check recomputes a quantity from the curated constants and compares it with a value the source states. Where that stated value is a number, it is also stored and verified in `data/sources/`. Each test docstring cites the claim.

**Rounding.** Since audit 2 ([deviation D11](../../preregistration.md#audit-2-2026-11-28-further-deviations)), every check is also evaluated over the rounding intervals of the printed inputs, as protocol §5 requires.
- Each printed value stands for every number that rounds to it: half a unit in its last stored digit, either side.
- The computed quantity's range over that box is found by evaluating every corner (`atlas.derive.rounding_checks`).
- A mismatch is reported only if this range does not overlap the stated value's own rounding interval.

Where a source gives no precision ("approximately 70", "around 20"), the tolerance is the curator's and is stated next to the test ([deviation D4](../../preregistration.md#addendum-2026-11-28-deviations-from-this-protocol)). A mismatch is reported as a finding; the data are never adjusted to remove it.

**Pre-registered checks:** Chinchilla's a = β/(α+β); DeepSeek LLM's M_opt·D_opt = C; Llama 3's allocation at its flagship budget; Jones' train/test trade-off. The DeepSeek and Jones checks were added only after review 1 found them missing. **Post hoc:** the Table 3 vs 6ND check, tokens per parameter, ScaleRL's window sensitivity, the o1 calibration check, the plausibility of Chinchilla-form fits, and all rounding intervals (audit 2).

## Results
<!-- BEGIN atlas:a3-findings -->
| Check | Computed (printed values) | Range over the rounding of the inputs | Stated in the source | Verdict |
|---|---|---|---|---|
| Chinchilla a = β/(α+β), printed (rounded) constants | 0.4516 | 0.4435–0.4597 | Table 2: 0.46 (its own interval 0.454–0.455 excludes this point estimate) | consistent within rounding |
| Chinchilla a = β/(α+β), unrounded constants | 0.4565 | 0.4564–0.4566 | Besiroglu et al.'s Table 1, next to these constants: 0.454 | **mismatch beyond rounding** (known) |
| Replication a = β/(α+β) | 0.5126 |  | printed: 0.5126 | consistent |
| Tokens per parameter at Gopher's budget: printed constants | 92.6 | 43.8–196.0 | replication paper: approximately 70 (budget not stated) | consistent within rounding |
| Tokens per parameter at Gopher's budget: unrounded constants | 59.1 |  | replication paper: approximately 70; these constants reach it at 4e+24 FLOPs | lower at this budget; budget not stated |
| Tokens per parameter at Gopher's budget: replication fit | 18.4 |  | replication paper: around 20 | consistent (curator tolerance) |
| ScaleRL asymptote spread across fit windows | 0.010 |  | stated margin ±0.02 | consistent |
| o1 highest digitized test-time point (%) | 74.88 |  | text: 74.0 | consistent (reading error) |
| Llama 3 tokens at the flagship budget from the printed (α, A) | 1.05e+13 | 7.61e+12–1.44e+13 | stated extrapolation: 1.655e+13 | **mismatch beyond rounding** |
| Chinchilla Table 3, C / 6ND for the 400M row | 1.000 | 0.834–1.222 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 1B row | 0.998 | 0.661–2.010 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 10B row | 1.000 | 0.663–2.008 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 67B row | 0.955 | 0.917–0.996 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | below the range at printed values, inside within rounding |
| Chinchilla Table 3, C / 6ND for the 175B row | 0.991 | 0.974–1.009 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 280B row | 0.999 | 0.968–1.031 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 520B row | 0.999 | 0.945–1.059 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 1T row | 0.998 | 0.661–2.009 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, C / 6ND for the 10T row | 1.002 | 0.642–2.082 | Table A4, the paper's FLOP count / 6ND: 0.99–1.1 | inside |
| Chinchilla Table 3, Gopher row at the paper's own FLOP count (App. F) / 6ND | 1.045 |  | Table A4: 0.99–1.1 | inside |
| DeepSeek LLM: product of the allocation prefactors (M_opt D_opt = C) | 1.0001 | 0.99982–1.00042 | Eq. 4 implies 1 | consistent within rounding |
| DeepSeek LLM: sum of the allocation exponents | 1.0000 | 0.99990–1.00010 | Eq. 4 implies 1 | consistent within rounding |
| Jones: test-compute cut per tenfold training, from the Fig. 9 slope | 15.8 | 14.1–17.8 | text: about 15 | consistent within rounding |

| Chinchilla-form fit | largest N fitted | largest D fitted | form value there | floor E | drawn as | verdict as drawn | verdict if read as a loss |
|---|---|---|---|---|---|---|---|
| aghajanyan2023/image-text | 6.7e+09 | 1e+11 | 64.28 | 2.47 | perplexity | plausible | implausible: above a uniform guess over 2^20 tokens even in bits |
| aghajanyan2023/image | 6.7e+09 | 1e+11 | 53.36 | 2.84 | perplexity | plausible | implausible: above a uniform guess over 2^20 tokens even in bits |
| aghajanyan2023/text | 6.7e+09 | 1e+11 | 18.37 | 2.42 | perplexity | plausible | plausible |
| aghajanyan2023/speech | 6.7e+09 | 1e+11 | 3.63 | 3.02 | perplexity | plausible | plausible |
| aghajanyan2023/speech-text | 6.7e+09 | 1e+11 | 3.36 | 2.69 | perplexity | plausible | plausible |
| krajewski2024/dense | 8.5e+07 | 6.6e+10 | 3.23 | 0.47 | loss | plausible | plausible |
| aghajanyan2023/molecules | 6.7e+09 | 1e+11 | 2.69 | 2.39 | perplexity | plausible | plausible |
| sardana2023/fit-le500 | 6e+09 | 1.23e+12 | 2.28 | 0.95 | loss | plausible | plausible |
| sardana2023/fit-le250 | 6e+09 | 6.15e+11 | 2.26 | 0.98 | loss | plausible | plausible |
| sardana2023/fit-le100 | 6e+09 | 2.46e+11 | 2.22 | 0.17 | loss | plausible | plausible |
| sardana2023/fit-all | 6e+09 | 1.51e+12 | 2.20 | 1.45 | loss | plausible | plausible |
| besiroglu2024/replication-fit | 1.6e+10 | 5e+11 | 2.06 | 1.8172 | loss | plausible | plausible |
| hoffmann2022/parametric-loss | 1.6e+10 | 5e+11 | 2.05 | 1.69 | loss | plausible | plausible |
| besiroglu2024/hoffmann-unrounded | 1.6e+10 | 5e+11 | 2.02 | 1.6934 | loss | plausible | plausible |
| cuervo2024/speech | 8.23e+08 | 8.5e+09 | 1.98 | 1.73 | loss | plausible | plausible |
| cuervo2024/speech-unigram | 3.09e+08 | 6.31e+09 | 1.87 | 1.42 | loss | plausible | plausible |
| aghajanyan2023/code | 6.7e+09 | 1e+11 | 1.66 | 0.16 | perplexity | plausible at the corner, but its floor E is a perplexity below one (impossible) | plausible |
<!-- END atlas:a3-findings -->

## Findings
1. **Chinchilla Approach 3 exponent: already known.** Hoffmann et al.'s Table 2 prints a point estimate for Approach 3 outside its own printed interval; no recomputation is needed to see this.
   - Over the rounding of the printed α and β, the computed a overlaps the printed a, so the printed constants agree with the printed exponent.
   - The unrounded constants (from the TeX source) give an a that does not overlap the value printed next to them in Besiroglu et al.'s Table 1, even allowing for rounding.
   - [Besiroglu et al. 2024](https://arxiv.org/abs/2404.10102) discuss the implausibly narrow interval and the effect of rounding (their §3.1–3.3). The atlas reproduces these points; it does not add a new finding here.
2. **Chinchilla Table 3 and C = 6ND: not a mismatch beyond rounding (corrected by audit 2).**
   - At the printed values, every row lies inside Table A4's range of the paper's FLOP count over 6ND, except the Gopher-sized budget, which lies below it.
   - That row's tokens are printed with two significant digits ("1.5 Trillion"). Over the rounding of its printed N and D, its ratio reaches the range.
   - At the paper's own FLOP count of the Gopher run (App. F: 6.3e23, against Rae et al.'s 5.76e23), the row lies inside the range.
   - Table A4 itself covers only models up to 6.8B parameters.
   - An earlier version reported this row as lying outside the range. That held only at printed values.
3. **Tokens per parameter implied by the parametric fits (clarified by audit 2).**
   - The replication fit implies a ratio close to Besiroglu et al.'s "around 20".
   - Besiroglu et al. state "approximately 70" for Hoffmann et al.'s parameters but do not say at which budget. The ratio grows with compute because b > a.
   - At Gopher's budget, the printed constants give a higher ratio and the unrounded ones a lower ratio. The stated ratio lies inside the range the printed constants span over their rounding, which is wide, because the ratio is very sensitive to α and β.
   - The unrounded constants reach the stated ratio only at a larger budget (in the table).
   - So Besiroglu et al.'s qualitative point is reproduced (Hoffmann et al.'s fit implies several times the ratio used to train Chinchilla), but their exact figure cannot be pinned to a budget from their text.
4. **DeepSeek LLM (pre-registered).** Over the rounding of the four-decimal printed constants, the prefactors' product contains one and the exponents' sum contains one, as M_opt·D_opt = C requires.
5. **Jones (pre-registered).** The fitted slope, printed with one decimal, implies a range of the cut in test-time compute per tenfold training compute that contains the round value stated in the text.
6. **ScaleRL.** The asymptotes refitted over different windows stay within the paper's stated error margin.
7. **Plausibility of Chinchilla-form fits (post hoc).** Each fit with stated fitted ranges is evaluated, in raw parameter and token counts, at the largest model and data sizes it was fitted on.
   - A fit is flagged if the predicted loss exceeds that of a uniform guess over a ceiling vocabulary (the generated table names it), even when the loss is read in bits, the most lenient reading. No tokenizer in these sources comes close to that size.
   - **Aghajanyan et al.: neither reading fits every printed constant (corrected by audit 2).**
     - Read directly as losses, their image and image-text fits are flagged. Against the paper's own shared vocabulary (stated in Sec. 4.2), the text fit is too.
     - Their Eq. 3, as printed, fits the log-sum-exp of the three terms to the measured loss itself, whereas Hoffmann et al., whose procedure they say they follow, fit it to the log of the loss. Taken literally, Eq. 3 makes the Chinchilla expression equal the exponential of the loss: the perplexity.
     - Read that way, every fit is plausible at its largest fitted sizes. But the code fit's floor E is below one, a perplexity that would mean a negative cross-entropy as N and D grow.
     - So the printed constants are inconsistent under either reading. The atlas draws these curves as perplexity, labelled as its own reading, and does not extrapolate the code fit.
     - The Table 1 caption calls them fits of the Chinchilla law. This is an inconsistency inside the source; the data are not adjusted.
   - All other fits pass. The bound is deliberately lenient, so passing it does not show a fit is plausible.
   - A first version of this check flagged fits whose reducible loss exceeded the irreducible term. That heuristic also flagged Aghajanyan et al.'s text and code fits and Krajewski et al.'s dense baseline, whose predicted losses are of the size actually measured for small models, so it was replaced ([learnings](learnings.md)).
8. **Llama 3 (pre-registered): a mismatch beyond rounding (strengthened by audit 2).**
   - The printed allocation constants, evaluated at the flagship budget, give considerably fewer training tokens than the extrapolation the paper states in the same section.
   - Even the most favourable corner of their rounding stays below the stated value, so rounding of the printed digits cannot explain the gap. An earlier version suggested it could.
   - The paper does not give enough information to tell whether the constants were fitted on a different quantity or the extrapolation used other values.
9. **o1 (post hoc).** The highest digitized test-time point agrees with the single-sample score stated in the post's text, within reading error. This independently checks the digitization calibration.

The checks run on every commit; see the CI workflow.
