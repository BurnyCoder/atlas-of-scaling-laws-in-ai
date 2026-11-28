# A3: Internal-consistency checks of extracted constants

**Status:** continuous (runs in CI) · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** `uv run atlas derive consistency` ([src/atlas/derive.py](../../../src/atlas/derive.py)) and [tests/test_consistency.py](../../../tests/test_consistency.py) · **Raw results:** [results/a3_consistency.json](../../../results/a3_consistency.json)

## Question
Do the constants transcribed into the atlas reproduce the derived quantities that each source states about itself? A transcription error in a constant usually breaks such a relationship. Rounding or inconsistency in the source shows up the same way.

## Method
Each check recomputes a quantity from the curated constants and compares it with a value the source states. Where that stated value is a number, it is also stored and verified in `data/sources/`. The tolerance is the rounding of the source's claim, and each test docstring cites the claim. A mismatch is reported as a finding; the data are never adjusted to remove it.

## Results
<!-- BEGIN atlas:a3-findings -->
| Check | Computed | Stated in the source |
|---|---|---|
| Chinchilla a = β/(α+β), printed (rounded) constants | 0.4516 | Table 2 prints 0.46 |
| Chinchilla a = β/(α+β), unrounded constants | 0.4565 | printed next to them: 0.454 |
| Replication a = β/(α+β) | 0.5126 | printed: 0.5126 |
| Tokens per parameter at Chinchilla budget: printed constants | 92.6 | replication paper: approximately 70 |
| Tokens per parameter at Chinchilla budget: unrounded constants | 59.1 | replication paper: approximately 70 |
| Tokens per parameter at Chinchilla budget: replication fit | 18.4 | replication paper: around 20 |
| ScaleRL asymptote spread across fit windows | 0.010 | stated margin ±0.02 |
| o1 highest digitized test-time point (%) | 74.88 | text: 74.0 |
| Llama 3 tokens at the flagship budget from the printed (alpha, A) | 1.05e+13 | stated extrapolation: 1.655e+13 |
| Chinchilla Table 3, 6ND / C for the 400M row | 1.000 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 1B row | 1.002 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 10B row | 1.000 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 67B row | 1.047 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 175B row | 1.009 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 280B row | 1.001 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 520B row | 1.001 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 1T row | 1.002 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |
| Chinchilla Table 3, 6ND / C for the 10T row | 0.998 | paper's FLOP count vs 6ND: 0.99-1.10 (Table A4) |

| Chinchilla-form fit | largest N fitted | largest D fitted | E | reducible loss there | ratio to E | verdict |
|---|---|---|---|---|---|---|
| aghajanyan2023/image-text | 3e+10 | 1e+11 | 2.47 | 58.316 | 23.61 | implausible |
| aghajanyan2023/image | 3e+10 | 1e+11 | 2.84 | 47.335 | 16.67 | implausible |
| aghajanyan2023/code | 3e+10 | 1e+11 | 0.16 | 1.435 | 8.97 | implausible |
| aghajanyan2023/text | 3e+10 | 1e+11 | 2.42 | 13.961 | 5.77 | implausible |
| aghajanyan2023/speech-text | 3e+10 | 1e+11 | 2.69 | 0.617 | 0.23 | plausible |
| hoffmann2022/parametric-loss | 1.6e+10 | 5e+11 | 1.69 | 0.356 | 0.21 | plausible |
| besiroglu2024/hoffmann-unrounded | 1.6e+10 | 5e+11 | 1.6934 | 0.331 | 0.20 | plausible |
| aghajanyan2023/speech | 3e+10 | 1e+11 | 3.02 | 0.557 | 0.18 | plausible |
| besiroglu2024/replication-fit | 1.6e+10 | 5e+11 | 1.8172 | 0.246 | 0.14 | plausible |
| aghajanyan2023/molecules | 3e+10 | 1e+11 | 2.39 | 0.282 | 0.12 | plausible |
<!-- END atlas:a3-findings -->

## Findings
1. **Chinchilla Approach 3 exponent.**
   - With the printed (rounded) constants, β/(α+β) agrees with Table 2 to two decimals.
   - With the unrounded constants recovered from the TeX source, it differs from the value printed next to them by more than third-decimal rounding.
   - So the printed interval for Approach 3 does not contain the exponent implied by the unrounded constants. The gap is small but real.
2. **Chinchilla Table 3 and C = 6ND.**
   - Every row lies inside the 0.99–1.10 range that the paper gives for its FLOP count relative to 6ND.
   - Only one row, the model the paper's own training run corresponds to, deviates noticeably from 6ND: its token count looks rounded up.
3. **Tokens per parameter implied by the parametric fits.**
   - The replication fit implies a ratio close to the "around 20" rule of thumb.
   - The original fit implies several times more. With the printed constants the ratio is higher still, so rounding alone changes this derived prescription substantially.
4. **ScaleRL.** The asymptotes refitted over different windows stay within the paper's stated error margin.
5. **Plausibility of Chinchilla-form fits.** Each fit with stated fitted ranges is evaluated at the largest model and data sizes it was fitted on.
   - Chinchilla, its replication, and three of Aghajanyan et al.'s modalities (speech, speech-text, molecules) give a reducible loss that is a fraction of the irreducible term, as a fit to measured losses should.
   - The other four Aghajanyan et al. fits (text, code, image, image-text) give a reducible loss several times the irreducible term. Their printed constants cannot reproduce measured losses when evaluated in raw parameter and token counts, and the paper does not state other units.
   - This is flagged in the source's caveats and on its overview tile. It was found after the protocol was written (post-hoc check).
6. **Llama 3.** The printed allocation constants, evaluated at the flagship budget, give considerably fewer training tokens than the extrapolation the paper states in the same section. The printed constants are probably rounded too coarsely, or refer to a different unit, to reproduce the paper's own prediction. This is post-hoc.
7. **o1.** The highest digitized test-time point agrees with the single-sample score stated in the post's text, within reading error. This independently checks the digitization calibration.

The checks run on every commit; see the CI workflow.
