# Semantic re-check of the `pretraining` batch (after review 1)

**Date:** 2026-11-28. **Trigger:** review 1 findings m1 (porian2024), m4 (brandfonbrener2024) and m9 (hu2024minicpm) are meaning errors that string verification cannot catch, so under the protocol the whole batch was re-read.

**Scope:** 19 sources: kaplan2020, hestness2017, porian2024, pearce2024, deepseek2024llm, llama3-2024, openai2023gpt4, sardana2023, hu2024minicpm, li2025farseer, choshen2024, ruan2024, gadre2024, bhagia2024, shukor2025, ye2024mixing, brandfonbrener2024, plus the seed sources hoffmann2022 and besiroglu2024.

**Method:**
- Every YAML was read in full and compared with `uv run atlas grep <arxiv_id> "<regex>" --version N` output (the same normalized text verification uses).
- Checks:
  - (a) constants attached to the right symbol, sign, equation or table, and locator;
  - (b) form, variable definitions, units and the x input;
  - (c) stated data ranges;
  - (d) stat names and meanings;
  - (e) prose that overclaims or attributes atlas inferences to the source;
  - (f) quotes in context.
- Every form law was evaluated at the ends of its x range and of its other-input ranges (script: `atlas.forms.load_forms` plus `atlas.load.load_source`).
  - All loss laws give plausible absolute values at their range ends, for example:
    - kaplan2020 L(N) from about 6.9 to 2.3 nats per token;
    - hoffmann2022 from about 3.4 to 2.0;
    - besiroglu2024 from about 3.3 to 2.1;
    - sardana2023 fits from about 3.5 to 2.2;
    - li2025farseer from about 0.69 to 0.42 bits per character.
  - No plausibility caveat was needed.

**Result:**
- 12 of the 19 sources changed; 7 needed no change.
- No critical or major errors were found.
- Minor errors fixed:
  - 11 meaning or attribution errors;
  - 3 wording or precision errors;
  - 3 completeness gaps: missing stated ranges, a missing caveat, a missing `param_def`.
- Fit ranges added:
  - `x.fit_range` on 12 laws (11 porian2024 rows, 1 hu2024minicpm law);
  - `other_inputs.D.fit_range` on 4 sardana2023 laws.
- After the edits, `uv run atlas verify --source <12 changed ids> --no-save` reports `0 failing items, 0 metadata problems`.

---

## porian2024: changed (review m1 and one further error)

1. **`laws[*].x` (`&compute`): `plot_range [1e16, 1e20]` → `fit_range [1.25e16, 2.56e19]`.**
   - Excerpt: "a FLOP grid of the form {1.25 x 10^16 * 2^i}_{i=0}^{11}" (Sec. 2.2).
   - Excerpt: "directly estimating N*(C_i) for all C_i in our FLOPs grid, and fitting a power law" (Sec. 2.3).
   - With i = 11, the top of the grid is 1.25e16 × 2^11 = 2.56e19.
2. **`kaplan-repro-owt2/-rw` `setup` (new anchor `&setup_repro`).**
   - Change: the metric "IsoFLOP curves of validation loss" → "…of smoothed training loss". `eval_set` now says that no validation loss was recorded for these runs, and `flop_convention` and the notes say the head is excluded from N.
   - Excerpt: "For FLOP values where validation loss is not available (specifically Section 3.1 and Appendix B) we use the smoothed training loss instead" (Sec. 2.3).
   - Excerpt: "the smoothed training loss matches the validation loss (where it is available) roughly to the validation loss's sampling error" (App. D).
3. **`adjusted-kaplan-rw` `setup` (new, not in the review).**
   - Problem: the shared note said the head is excluded "for the Kaplan reproduction rows only". This row also discounts the head and uses the long warmup.
   - Change: the row has its own setup, which says that the paper does not state whether validation or training loss was used here.
   - Excerpt: "trained with the tuned hyperparameters of Section 3.5 but with the long warmup and discounting the model head in the FLOP counts" (Fig. 18 caption, App. H).
4. **The other rows' `setup.notes`:** "the plotted range is display-only" → "the fitted range is the evaluation FLOP grid of Sec. 2.2". No constants changed; all 46 items still verify.

## brandfonbrener2024: changed (review m4)

1. **`explain.expert`:**
   - Old: "…paired by compute (train-to-train) or evaluated on two sets (train-to-test, test-to-test)…"
   - New: the three relations as the paper defines them:
     - train-to-train: train losses of two models trained on different datasets, paired by compute;
     - train-to-test: the train loss and a downstream test loss of a single model;
     - test-to-test: test losses of two models trained on different datasets, paired by model and dataset size.
   - Excerpt: "(3) the test losses of two models trained on two separate train datasets (test-to-test)" (abstract).
   - Excerpt: "Like train-to-train prediction, we find a shifted power law when pairing models by model and dataset size" (Sec. 1).
2. **`setup.notes`:** now describes all three pairings (same excerpts).

## hu2024minicpm: changed (review m9)

1. **New caveat on units (atlas inference, marked as such).**
   - Problem: the text never states the units of N and D in N_opt/D_opt = K²(C/6)^η.
   - Atlas arithmetic with K² = 0.01 and η = −0.10 over the study's compute range:
     - in raw counts: D/N ≈ 4,200–10,900;
     - with N and D in billions: D/N ≈ 66–173.
   - Only the second reading is of the same order as the paper's 192.
     - It also brackets 192 once K² rounding is allowed: 132–346 at K² = 0.005.
   - Either way, 192 lies above the largest budget of the data grid, 60N. So the stated optimum extrapolates the loss fit beyond the measured data budgets.
   - Excerpt: "N(B) represents the number of non-embedding parameters of the models, measured in billions" (Table 8 caption).
   - Excerpt: "the data size should be 192 times larger than the model size on average" (Sec. 4.5).
2. **`x`: `plot_range [1e18, 1e22]` → `fit_range [9.6e16, 1.44e21]`.**
   - This is atlas arithmetic, noted in `setup.notes`: C = 6ND at 0.04B × 10N and at 2B × 60N.
   - The derivation is justified because Sec. 4.5 states both the size range and the data grid, and the paper uses C = 6ND.
   - Excerpt: "training SLMs of 6 sizes ranging from 0.04B to 2B, each with 6 decayed models starting from the checkpoint of 10N to 60N data" (Sec. 4.5).
3. **`setup.param_def`: `unknown` → `non-embedding`.**
   - Basis: Table 8, whose caption says it lists "the models in the scaling curve".
   - The note records that Table 8's sizes (0.009–0.499B) do not all match the Sec. 4.5 range.
4. **`stats.K_squared.note`:** adds that the units are not stated (see the caveat). The plotted relative curve, i.e. the exponent η, does not depend on the units.

## openai2023gpt4: changed

1. **`stats.loss_fit_max_compute_ratio.note`, `stats.humaneval_fit_max_compute_ratio.note`, `explain.expert`: the meaning was inverted.**
   - Old note: "had at most this many times less compute". Taken literally, this says the fitting runs used at least 1/10,000 of GPT-4's compute.
   - The abstract states the opposite bound. So these are minimum factors: each fitting run used at most 1/10,000 (loss) or 1/1,000 (HumanEval) of GPT-4's compute.
   - The prose now says "at least … times less compute than GPT-4" and explains the report's wording.
   - Excerpt: "based on models trained with no more than 1/1,000th the compute of GPT-4" (abstract).
   - Excerpt: "using at most 10,000x less compute than GPT-4" (Sec. 3.1).
2. **`caveats[1]`:** "can worsen with scale" → "may occasionally worsen with scale".
   - Excerpt: "For an individual problem in HumanEval, performance may occasionally worsen with scale" (Sec. 3.2).

## gadre2024: changed

1. **`stats.downstream_rel_error_compute_optimal_percent.note` and `…_overtrained_percent.note`: the meaning was wrong.**
   - Old: "Average top-1 error of the … target". New: relative error of the *predicted* average top-1 error, naming each target.
   - Excerpt: "predict, using 20x less compute, the downstream performance of a 6.9B model … to within 0.05% relative error" (Sec. 4).
2. **`caveats[0]`:** wording aligned with the source ("significantly more noisy"; the largest model removed from the downstream fit).
   - Excerpt: "if we remove the 1.4B model for the Equation (5) fit, relative error jumps, for instance, from 0.05% to 10.64%" (Sec. 4).

## hestness2017: changed

1. **`model-size-growth.stats.beta_g_low/beta_g_high` → new stats-only law `data-exponent-range`.**
   - Problem: these are generalization-error exponents in data, not model-size exponents, so they were attached to the wrong law.
   - Excerpt: "we find empirically that β_g usually settles between -0.07 and -0.35" (Sec. 1).
2. **`explain.expert`:**
   - Old: "range from {{word-lm-lstm.a}} … to {{image-resnet-xent.a}}". This omitted the steeper top-5 exponent.
   - New: Table 1's range, plus the text's {{image-resnet-top5.a}}.
   - Excerpt: "the exponent for top-5 classification error is β_g=-0.488" (Sec. 4.3).
3. **`caveats[2]`:**
   - Old: "learning curves leave the power-law region at very small and very large data sizes".
   - New: the paper *sketches* a small-data region and an irreducible-error region, and says the real applications studied had not reached the latter.
   - Excerpt: "we have yet to reach the irreducible error region for real applications in this study" (Sec. 5.1).

## bhagia2024: changed

1. **`setup.param_def`: `unknown` → `non-embedding`.** The notes now state that the ladder's N counts non-embedding parameters.
   - Excerpt: "We define four model sizes N ∈ {190M, 370M, 760M, 1.3B} (considering only non-embedding parameters)" (Sec. 2.1).

## sardana2023: changed

1. **`other_inputs.D` of the four fits: `plot_range [1e9, 1e13]` → `fit_range`.**
   - Values: [1.51e9, 2.46e11] (≤100), [1.51e9, 6.15e11] (≤250), [1.51e9, 1.23e12] (≤500), [1.51e9, 1.51e12] (all).
   - These are atlas arithmetic: parameters × tokens-per-parameter over the Table 4 runs under each cap.
   - The 47 runs reproduce the paper's count of 47 models. The notes state that the covered region is not rectangular.
   - Excerpt: "we train 47 models ranging from 150M to 6B parameters, on various data budgets from 10 to 10,000 tokens per parameter" (Sec. 1).
2. **New caveat:** no parametric fit describes the 150M long-ratio runs.
   - Excerpt: "none of of our parametric curves fit our 150M long-ratio training results well" (Sec. 4).

## choshen2024: changed

1. **`caveats[0]`:**
   - Old: seed variation is "comparable to many effects that published pretraining experiments report".
   - New: it is "as large as the smallest effects that most published controlled pretraining experiments report".
   - Excerpt: "Most published controlled experiments on pretraining decisions, report changes between 4% and 50%" (Sec. 1).
2. **`explain.expert`:** "several small models can be more informative" → "is sometimes more useful", tied to seed variability as in the source.
   - Excerpt: "training multiple small models is sometimes more useful than training a single large one" (abstract).

## besiroglu2024: changed

1. **`hoffmann-unrounded.stats.a_printed.note`:**
   - Old: "printed next to the unrounded constants". This was ambiguous about who printed it.
   - New: the value is the replication's Table 1 entry for Hoffmann et al.'s estimate. Hoffmann et al.'s own Table 2 prints 0.46 (0.454, 0.455).
   - Excerpt: "We show the estimate from Hoffmann et al. along with our estimates for comparison" (Table 1 caption).
2. **`explain.expert`:**
   - Old: the discrepancy was attributed to early stopping alone, which was also said to explain the narrow intervals.
   - New: both stated factors, early stopping and rounding. Neither is tied specifically to the intervals.
   - Excerpt: "Two factors explain these findings: firstly, the optimizer … stopped before convergence … and secondly, the parameter estimates … are rounded" (abstract).

## ruan2024: changed

1. **`setup.eval_set`:** "public pretrained and instruction-tuned models" → "public pretrained base models". Instruction-tuned and proprietary models are analysed separately.
   - Excerpt: "For this analysis, we consider only pretrained base models to avoid the complexities introduced by instruction tuning" (Sec. 3.1).

## hoffmann2022: changed

1. **`caveats[6]` (rounding):**
   - Problem: the tokens-per-parameter difference between printed and unrounded constants is atlas arithmetic, about 93 vs 59 at 5.76e23 FLOPs. It was attributed to besiroglu2024, which states only that rounding biases predictions and worsens the fit.
   - Change: the caveat now separates the replication's claim from the atlas arithmetic.
   - Excerpt: "rounded in a way that results in substantial bias in the predictions of the scaling law" (besiroglu2024, abstract).
2. **`approach2-a.fit_method`, `approach3-a.fit_method`:** now say that the intervals are 10th–90th bootstrap percentiles, as `approach1-a` already did.
   - Excerpt: "The 10th and 90th percentiles are estimated via bootstrapping data" (Table 2 caption).

## No change

- **kaplan2020:**
  - Constants and units match Eq. 1.1–1.3 and Tables 2, 3, 4 and 6: PF-days, non-embedding N, S_min.
  - The study ranges "768 to 1.5 billion non-embedding parameters" and "22 million to 23 billion tokens" (Sec. 3) are recorded.
  - C_min laws keep display ranges because only "eight orders of magnitude" is stated.
  - The one-layer exclusion and the poor fit at about 2e7 tokens match the text.
- **pearce2024:** 0.49 and 0.74 (Table 1), 0.78 for the Epoch AI specification and 0.74 for the Chinchilla specification (Sec. 3), and 0.46 → 0.49 for schemes 3 → 4 are attached correctly.
- **deepseek2024llm:**
  - Eq. 1 and Eq. 4 constants, the 1e17–2e19 and 1e17–3e20 ranges, and the Table 4 exponents match.
  - The "speculation" in the caveat matches "An intuitive speculation for this finding" (Sec. 3.3).
  - Plausibility holds: M_opt × D_opt = 1.000 C.
- **llama3-2024:** (α, A) = (0.53, 0.29) are defined for training tokens; the range is 6e18–1e22. The caveat's arithmetic is correct: the printed constants give about 1.05e13 tokens at 3.8e25, against the stated 16.55T.
- **li2025farseer:** the Eq. 15 constants and the App. F ranges (non-embedding N, 2.01e8–6.37e9; D, 1e9–5.12e11) match. The values at the range ends are plausible (0.42–0.69 BPC).
- **shukor2025, ye2024mixing:** Table 2 MRE values, the "10-20 runs", Eq. 1/Eq. 7 of the mixing law, and 73% / 48% match the text.

## Remaining doubts

- hu2024minicpm: the unit reading is an inference. The fitted constants are only inside figure images, which were not downloaded, and the derived compute range uses the Sec. 4.5 sizes, which Table 8 does not fully match.
- porian2024: the fit range assumes that every row used the full grid, as Sec. 2.3 says. Which loss App. H uses is not stated.
- openai2023gpt4: the corrected reading relies on the abstract's phrasing.
- Without a stated range, these laws keep display-only ranges:
  - hoffmann2022 Approaches 1 and 3;
  - kaplan2020's C_min, C, N_opt and D_opt laws, and its S input;
  - hestness2017's relative laws.
- `uv run atlas build` currently fails on files of other batches (first setlur2025's prose, now a YAML error in metr2026timehorizons.yaml). This batch's files parse, and verify passes for them.
