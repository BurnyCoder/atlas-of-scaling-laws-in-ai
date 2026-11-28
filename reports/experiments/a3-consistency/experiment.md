# A3: Internal-consistency checks of extracted constants

**Status:** continuous (runs in CI) · **Pre-registered:** [preregistration.md §6](../../preregistration.md) · **Code:** [tests/test_consistency.py](../../../tests/test_consistency.py)

## Question
Do the constants transcribed into the atlas reproduce the derived quantities that each source states about itself? A transcription error in a constant usually breaks such a relationship. Rounding or inconsistency in the source shows up the same way.

## Method
Each test recomputes a quantity the source states, from the curated constants. The tolerance is the rounding of the source's claim. Every test docstring cites the claim it checks. A mismatch is reported as a finding and is not corrected in the data.

## Findings so far
1. **Chinchilla Approach 3 exponent.**
   - Hoffmann et al. 2022 derive a = β/(α+β); Table 2 prints a = 0.46.
   - The rounded constants printed in Eq. 10 give 0.452.
   - The unrounded constants (recovered from the TeX source by Besiroglu et al. 2024) give 0.4565. The value printed next to those constants, and the interval in Hoffmann et al. Table 2, is 0.454.
   - So the printed interval (0.454, 0.455) does not contain β/(α+β) computed from the unrounded constants. The gap is small but beyond rounding.
2. **Chinchilla Table 3 against C = 6ND.**
   - Eight of the nine rows satisfy C = 6ND within 1%.
   - The 67B row deviates by about 5%: 5.76e23 / (6 × 67e9) = 1.43 trillion tokens, but the table prints 1.5 Trillion.
   - The paper's own FLOP count differs from 6ND by factors of 0.99–1.10 (Table A4), so the row is within the paper's stated range, but it is the only row that deviates noticeably.
3. **Tokens per parameter implied by the parametric fits.** Under C = 6ND at the Chinchilla budget:
   - The replication fit (Besiroglu et al.) implies about 18 tokens per parameter, consistent with "around 20".
   - The original fit with unrounded constants implies about 59. With the printed, rounded constants it implies about 93.
   - Besiroglu et al. quote "approximately 70". Rounding alone changes the implied ratio substantially.
4. **ScaleRL.** The sigmoid reaches half its gain at C_mid, as Eq. 1 requires. The asymptotes refitted over the different windows of App. A.7 stay within the stated ±0.02 margin.
5. **o1.** The highest digitized test-time point (about 74.9%) agrees with the 74% pass@1 stated in the post's text, within reading error.

The checks run on every commit; see the CI workflow.
