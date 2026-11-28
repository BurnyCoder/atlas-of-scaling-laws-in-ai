# Re-check of the test-time batch (protocol §5, triggered by review-1)

**Date:** 2026-11-28. **Trigger:** review-1 finding M5 (sadhukhan2025kinetics) and minor findings m2, m3, m16, m17, m19 in this batch.

**Scope:** all 23 sources of the batch: snell2024, brown2024monkeys, schaeffer2025monkeys, wu2024inference, jones2021, muennighoff2025s1, arc2024o3, anthropic2025extended, anthropic2025claude37, anthropic2025opus45, google2025flash, gemini2025report, openai2025o3, openai2025gpt5, chen2024calls, li2022alphacode, sadhukhan2025kinetics, setlur2025, singhi2025, agarwal2025tts, roberts2026t2, li2026tail, openai2024o1.

**Method:**
- Each YAML was read in full.
- Every constant, stat, quote, setup field, caveat and explanation was compared with `uv run atlas grep` output on the pinned version.
- Charts whose content the prose describes were viewed directly: the Anthropic AIME and GPQA charts, the Gemini 2.5 Flash budget chart and the o3 AIME cost chart.
- Checks:
  - (a) constant attached to the right symbol, sign and locator;
  - (b) form, variable definitions, units and x input;
  - (c) fit ranges;
  - (d) stat meanings: oracle vs practical, units, pass@k definitions;
  - (e) overclaiming, and atlas inferences attributed to the source;
  - (f) quote context;
  - (g) `vendor_reported`.

**Validation:**
- `uv run atlas verify --source <21 changed ids> --no-save`: 0 failing items, 0 metadata problems.
- An isolated schema, prose and quote check of the batch: no errors.
- `uv run atlas build` passes (135 sources, 32 forms).

## Summary

| | Count |
|---|---|
| Sources checked | 23 |
| Sources changed | 21 |
| Sources with no change | 2 (wu2024inference, arc2024o3) |
| Fit ranges added | 15 laws in 2 sources: schaeffer2025monkeys (13 laws), singhi2025 (2 laws) |
| Review-1 findings fixed | 1 major (M5) and 5 minor (m2, m3, m16, m17, m19; for m3 the axis label was already correct, and a note was added) |
| New findings fixed | 3 major (brown2024monkeys caveat, openai2025o3 chart reading, li2026tail metric) and about 25 minor |

## Per source

### sadhukhan2025kinetics (M5, major)

- **`stats.sparse_gain_low_cost_points.note`**
  - Old: "Stated as over this many points of AIME accuracy in low-cost regimes."
  - New: marked as oracle top-k sparse attention, which the paper uses as an upper bound.
  - Source: "We use an oracle algorithm A= top- k here to present an upper bound of sparse attention." (Fig. 8 caption)
- **`stats.sparse_gain_high_cost_points.note`:** marked as oracle top-k (upper bound).
- **New stats for the practical method:**
  - `block_topk_gain_low_cost_points` = 45;
  - `block_topk_resource_reduction_x` = 8.58.
  - Source: "improving accuracy by 45 points in the low-cost regime and achieving equivalent accuracy while using 8.58 x fewer resources" (Sec. 5; also Sec. 1)
- **`setup.metric`**
  - Old: "problem-solving accuracy on AIME at matched inference cost".
  - New: AIME24; Best-of-N is the oracle solving rate (coverage), which the paper describes as an upper bound.
  - Source: "the oracle Best-of- N … which measures the solving rate for verifiable problems and suggests an upper bound via TTS" (Sec. 2)
- **`stats.size_threshold_params.note`:** applies to the Qwen3 series; the paper reports 7B for DeepSeek-R1-Distilled-Qwen.
  - Source: "consistent in DeepSeek-R1-Distilled-Qwen series, while the critical model size becomes 7B" (Sec. 3.1)
- **`setup.eval_set` and `setup.notes`:** "AIME (with best-of-N …)" became AIME24 (main text) plus AIME25 and the 50-problem LiveCodeBench v5 subset (Secs. 8–9); the notes add the model range (Qwen3 from 0.6B to 32B) and the B200 hardware reference.
- **New quote** (Fig. 9 caption, CC BY): "Although upper bounded by the oracle top-k attention performance, block top- k achieves a good trade-off…".
- **New caveat:** the headline gains use oracle top-k attention and oracle coverage; the practical block top-k method gains less.
- **`summary` and `explain.expert`:** now separate the oracle upper bound from the practical block top-k result, and say that the threshold applies to the main Qwen series.

### anthropic2025claude37 (m2, minor)

- **Deleted `stats.max_thinking_tokens` (128000).** It was attached to the SWE-bench law, which was run without extended thinking.
  - Source: 'Our main "no extended thinking" pass@1 result simply equips the model with the two tools' (appendix)
- **`setup.notes`:** now say that the standard score is the "no extended thinking" scaffold and the high-compute score samples parallel attempts with the same scaffold. They also note that the headline pass@1 counts the 11 unrunnable tasks as failures.
  - Source: "For our vanilla pass@1 score we are counting the 11 unsolvable problems as failures" (appendix)

### anthropic2025extended (m3, minor)

- **Checked against the chart image.** The chart's subtitle is "vs. actual thinking token usage" and its x axis is "Tokens used per problem (log scale)", so the existing x label (tokens used) is correct.
- **`summary`:** now says that the post's text speaks of tokens allowed, while the chart plots tokens actually used.
  - Source: "according to how many thinking tokens it's allowed per problem. Note that even though we allow Claude to use the entire thinking budget, it generally stops short." (caption)
- **`setup.notes`:** add the chart's labels and the budgets, 2k to 64k.
- **GPQA chart (also viewed):** y axis "Mean pass rate", N from 1 to 256. No change.

### jones2021 (m16, minor)

- **Notes added to three stats.** The atlas computed each against the Table III constants (plateau = −270·S + 570; incline = 510·log10 C − 430·S − 4400).
  - `perfect_play_compute_growth_per_board_size_x` (7): follows from the constants. The incline reaches zero where log10 C rises by 430/510 per size, a factor of about 7.
  - `takeoff_compute_growth_per_board_size_x` (4): not implied by the constants, which give about 2.1×. Stored as a separate statement of the paper.
  - `random_to_perfect_elo_per_board_size` (500): the paper calls it a property of the game, so it is a separate measurement. The plateau falls by only 270 Elo per size.
  - Source: "the distance between random and perfect play is a property of the game itself rather than of the agent" (Sec. IV-A 4)
- **New caveat:** states this, as the atlas's own calculation.
- **`setup.notes`:** now give the per-run compute caps (Table II: 1E+12 FLOPS-seconds for the 3×3 board up to 1E+17 for the 9×9 board). The lowest compute in the fit is not stated, so x stays display-only.

### muennighoff2025s1 (m17, minor)

- **`caveats[2]`**
  - Old: "…distilled from a stronger proprietary model, so the result shows how cheaply … can be imitated".
  - New: the fact (distilled from Gemini Thinking Experimental) is kept, and the interpretation is labelled as an atlas inference, not a claim of the paper.
  - Source: "reasoning traces and answers distilled from Gemini Thinking Experimental" (Sec. 1)
- **`caveats[1]`:** the granularity argument is labelled as an atlas inference; the Table 4 gain on AIME 2024 is one problem (50.0 to 53.3 on 30 problems).

### snell2024 (m19, minor)

- **`explain.expert`**
  - Old: "policy choosing between sequential revisions and verifier-guided search".
  - New: the policy picks hyperparameters within one mechanism, per prompt (the search settings with a PRM, or the ratio of revisions to parallel samples).
  - Source: "chooses hyperparameters corresponding to a given test-time strategy for maximal performance benefits on a given prompt" (Sec. 3.1)
- **`explain.expert` and `stats.efficiency_gain_vs_best_of_n_x.note`:** the abstract says "more than 4x"; the body says "up to 4x" and "nearly outperform" (16 vs 64 generations); the conclusion says 2–4×.
  - Source: "can nearly outperform best-of-N using up to 4x less test-time compute (e.g. 16 verses 64 generations)" (Sec. 5.3)
- **`caveats[0]`**
  - Old: "not interchangeable".
  - New: "may not be one-for-one exchangeable".
  - Source: "current approaches to scaling test-time compute may not be 1-to-1 exchangeable with scaling pretraining" (Sec. 1)
- **`summary`:** reworded to match.

### brown2024monkeys (new finding, major)

- **`caveats[1]`**
  - Old: "per-problem success rates are themselves log-linear in the number of samples".
  - New: on each problem the failure rate falls exponentially with the number of samples.
  - Source (schaeffer2025monkeys): "on each problem, the failure rate should fall exponentially with the number of attempts" (abstract)
- **`setup.eval_set` (both laws):** the MATH set is now given as 128 random test problems.
  - Source: "we evaluate on 128 random problems from this dataset's test set" (Sec. 2)
- **`explain.expert`:** "rises roughly log-linearly" became "often rises roughly log-linearly", matching the abstract's "often log-linear".

### schaeffer2025monkeys (fit range added)

- **`x` (shared anchor of all 13 laws):** `plot_range [1, 10000]` became `fit_range [1, 10000]`.
  - Source: "Large Language Monkeys … indeed drew 10,000 independent attempts per problem … until a maximum limit of 10,000 attempts was hit" (App. A)
- **`setup.eval_set`:** 128 MATH problems (Table 1) and 159 HarmBench prompts.
- **`setup.notes`:** minibatches of 60.
- **`caveats[2]`:** the exponent-depends-on-problem-mix argument is labelled as an atlas inference.
- **`explain.expert`:** "the aggregate decays as k^−b" became "the aggregate negative log success, which is close to the aggregate failure rate at large k, decays as k^−b".

### anthropic2025opus45 (minor)

- **`summary`, `setup.metric`, `setup.notes`, `explain.expert` and the stat note:**
  - Old: "its predecessor's best score".
  - New: "Sonnet 4.5's best score" (a different, earlier model). "Sonnet 4.5" was added to `data/names.d/testtime.yaml`.
  - Source: "Opus 4.5 matches Sonnet 4.5's best score on SWE-bench Verified, but uses 76% fewer output tokens" (Developer Platform section)
- **`caveats[1]`:** labelled as the atlas's reading.

### google2025flash (minor)

- **Checked against the chart image.** GPQA diamond rises from 0K to 24K; LiveCodeBench v5 is flat between 16K and 24K. The existing prose is correct.
- **`setup.eval_set`:** "LiveCodeBench" became "LiveCodeBench v5 (as labelled in the chart)".
- **`setup.notes`:** add the budgets plotted (0K, 8K, 16K, 24K) on a linear axis.

### gemini2025report (minor)

- **`explain.expert`**
  - Old: "see the Gemini 2.5 Flash launch post for the budget range".
  - New: the report's text does not state the range; the Flash post states it for that model. The old wording implied that the range applies to the report's Figure 4.

### openai2025o3 (new finding, major)

- **Checked against the chart image `o3-o4_AIME2025.png`:**
  - y axis: AIME 2025 accuracy, no tools; x axis: estimated inference cost on a log scale.
  - o3 at low effort is cheaper than o1 at low effort but scores lower (about 0.66 vs 0.70).
- **`explain.layman`**
  - Old: "at low, medium and high thinking settings it scores higher … than its predecessor at any given cost".
  - New: the medium and high settings score above every o1 setting at lower or similar cost.
- **`explain.expert`**
  - Old: "o3's frontier strictly above o1's".
  - New: the same reading as the layman text, marked as read from the chart, plus the low-effort exception.

### openai2025gpt5 (minor)

- **`stats.aime2025_no_tools_percent`:** note added that this is GPT-5 with thinking, no tools, at high reasoning effort.
  - Source: "All models are evaluated at high 'reasoning effort' settings." (Methodology)
- **`caveats[1]`:** labelled as the atlas's reading.

### chen2024calls (minor)

- **`caveats[0]`**
  - Old: "real tasks have a continuum of difficulties, which the model approximates".
  - New: the theorems' two-level assumption, and the stated scope (tasks with a small number of possible answers that support majority voting).
  - Source: "tasks with a fairly small number of possible responses (e.g., multiple-choice questions) that support a majority vote" (Sec. 1)
- **`explain.expert`:** the optimum match is on "synthetic" bi-level datasets.

### li2022alphacode (minor)

- **`codeforces.setup.notes` added:** the contest system was the 41B + 9B ensemble with clustering, which was slightly worse than the 41B model alone on the test set.
  - Source: "The system was an ensemble of 41B and 9B models with clustering, which performed best on our validation set but turned out to be slightly worse" (Sec. 5.1)

### setlur2025 (minor)

- **`explain.expert`**
  - Old: "Experiments with distillation versus RL on math reasoning".
  - New: distillation vs RL on a didactic task; distillation vs verifier-based best-of-N on math, including the s1 baseline. Verifier-free methods can win when heterogeneity is low.
  - Source: "we compare … the s1 model … trained with a verifier-free approach: supervised distillation, and our simple VB method: best-of-N search" (Fig. 8 caption)

### singhi2025 (fit range added; minor)

- **`x` (laws `s-opt` and `v-opt`):** `plot_range [1, 20000]` became `fit_range [3, 32896]`. The atlas computed it as C = S(1+2V) at the corners of the stated grid.
  - Source: "We sample up to 128 solutions per problem and up to 128 verifications per solution" (Sec. 5.2); "λ=2 for GenRM-FT" (Sec. 4)
- **`setup.eval_set`:** the 128-problem MATH subset, the 64-problem GPQA diamond subset and AIME24.
- **`stats.genrm_gain_points`:** note added that the paper writes "3.8%" and the atlas reads it as percentage points.

### agarwal2025tts (minor)

- **`setup.eval_set`**
  - Old: "four reasoning datasets including GPQA".
  - New: GPQA Diamond, AIME 2024, AIME 2025-I and AIME 2025-II (Table 3).
- **`caveats[0]`:** the point that the recipe is derived on the same benchmarks it is reported on is labelled as the atlas's reading.
- **New caveat and stat notes:** the abstract's 7B–235B range does not obviously match the listed models, which include DeepSeek-R1 and name no 7B model.
  - Source: "eight open-source LLMs (7B to 235B parameters)" (abstract) vs the model list (Sec. 2.2)
- **`explain.expert`:** "stated as spanning".

### roberts2026t2 (minor)

- **`setup.notes`:** "tens of millions to under a billion" became the stated values: 37M–901M optimal sizes; a grid of 5M–901M parameters and 1.25e16–2.56e19 training FLOPs (App. C.1).
- **`caveats[0]`:** labelled as the atlas's reading.

### li2026tail (new finding, major)

- **`setup.metric` and `y.label`**
  - Old: "reward-model score of the selected answer".
  - New: total reward, the sum over test problems of the best outcome-reward-model score (Skywork-Reward-V2-Llama-3.1-8B).
  - Source: "we employ the total reward as our primary metric, defined as the accumulated sum of maximum rewards across the test set" (Sec. 5.1)
- **`setup.eval_set`:** "a Qwen 7B model" became Qwen2.5-7B-Instruct (Fig. 2 caption).
- **`explain.expert`:** "score" became "total reward".

### openai2024o1 (minor)

- **`explain.expert`:** the "less than two decades per panel" statement is labelled as the atlas's reading of the minor ticks.
- **Checked against the post with no change:** the stats (74, 83, 93, 12 on the 2024 AIME exams) and `vendor_reported`.

### wu2024inference: no change

- The regression log10 C = 1.19 log10 N + 2.03 matches the form `log10_linear` with N on x.
- The stats match Sec. 1 and Sec. 4.2.
- The range of compute-optimal model sizes is not stated, so `plot_range` stays.

### arc2024o3: no change

- All table values, the 172× ratio and the $80/M repricing match the page.
- The existing caveat is correct: the public high-efficiency cost ($167 per task) was not repriced (111M tokens × $80/M would give $8,880).
- `vendor_reported: false` is correct, because ARC Prize is not the vendor.

## Remaining doubts

- **jones2021:** the paper's definitions of the 4× takeoff and the 500 Elo gap are not given precisely enough to tell whether they come from a different measurement or contradict the fit.
- **Laws with forms that still have only `plot_range`:**
  - jones2021 frontier and train-test: the lowest compute is not stated;
  - wu2024inference: which sizes were compute-optimal is not stated.
- **Figure readings used in prose** (o3, Gemini Flash, Anthropic charts) were viewed, not digitized.
- **The singhi2025 fit range is derived** by the atlas from the stated grid and λ.
- **agarwal2025tts:** the stated parameter range is recorded as printed, despite the mismatch with the model list.
- **Build:** `atlas build` passed after the review fixes. During the re-check it failed for a while on YAML errors in files from other batches that were being edited at the same time (hu2024minicpm, besiroglu2024, metr2026timehorizons). Once those were fixed it passed again: "built atlas: 135 sources, 32 forms".
