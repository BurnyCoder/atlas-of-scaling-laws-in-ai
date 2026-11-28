# Semantic re-check of the `rllimits` batch

**Date:** 2026-11-28.

**Trigger:** review 1 found meaning errors (M3, m6, m11, m14, m20, m21, m23) in this batch ([review-1.md](review-1.md)). Under protocol §5, any error triggers a full semantic re-check of its batch.

**Scope:** all 31 sources of the batch. These are the 28 `rllimits` sources plus the seed sources khatri2025scalerl, ord2025rlscale and ord2025logx.

**Method:** each YAML was read in full and every item was compared with `uv run atlas grep` output from the pinned source. On Windows, `PYTHONIOENCODING=utf-8` must be set, otherwise grep output stops silently at non-cp1252 characters. Each source was checked for:
- **(a)** each constant attached to the right symbol, sign, equation or table, and locator;
- **(b)** the form against the paper's equation, including variable definitions, units and the input on x;
- **(c)** `fit_range` wherever the source states the range of the data;
- **(d)** stat names and meanings;
- **(e)** prose that overclaims or attributes the atlas's own inferences to the source (these are now marked "atlas inference" or "atlas computation");
- **(f)** quotes fair and in context;
- **(g)** `vendor_reported` for lab posts.

Severity follows review 1: **critical** means wrong data or a misleading site claim; **major** means a methodological flaw or likely error; **minor** means wording or clarity. A stated data range that was not recorded counts as major (as M3 did), because the site then draws the curve as if the range were unknown.

**Shared files:** no edits to `data/forms.d/rllimits.yaml` or `data/names.d/rllimits.yaml` were needed. The four forms (`hilton_intrinsic`, `saturating_efficiency`, `sae_joint_latents_sparsity`, `elo_log10_compute`) match Hilton et al. Eq. 1, the saturating learning-efficiency law of Tan et al. (k = K_max/2 at N = N_0), Gao et al. Eq. 3 and Zheng et al. Eq. 4.

## Summary

| | Count |
|---|---|
| Sources re-checked | 31 |
| Sources changed | 24 |
| Sources unchanged (verified correct) | 7: kimi2025k15, yue2025rlvr, elkishky2025, gao2024sae, lourie2025, li2025misfitting, sengupta2025upscale |
| Laws given an `x.fit_range` | 8 (zheng2026rlcraftax ×2, khatri2025scalerl ×2, hilton2023 ×4) |
| Laws given an `other_inputs.E.fit_range` | 4 (hilton2023) |
| Errors fixed | critical 0, major 6, minor 56 |

The six major errors are all ranges the source states but the atlas did not record:
- Zheng: the Elo laws, [1e15, 1e17].
- ScaleRL: the batch-2048 run, [1.5k, 50k] GPU-hours, and the Scout run, [1.5k, 16k].
- Hilton: the model-size ranges for Procgen, Dota 2 and MNIST.

No constant had a wrong value, sign or symbol.

**Final verification:** `uv run atlas verify --source <the 24 changed ids> --no-save` gives `verification (not saved): 0 failing items, 0 metadata problems`, and `uv run atlas build` passes (135 sources, 32 forms).

**Remaining doubts:**
- **hilton2023:** Sec. 3 says the largest model is 8× the default, but the App. D width list implies 32×. The narrower, text-stated range is recorded.
- **khatri2025scalerl:** the base `ScaleRL` row of Table 1 is not tied to a stated fit window. The Scout lower bound relies on the general rule "unless noted otherwise, all our scaling fits begin after ~1.5k GPU hours".
- **liu2025prorl:** the paper prints two different sets of gains (Sec. 1 vs Sec. 3.4). Both are now recorded, with a caveat.
- **yue2025rlvr:** the base-model size in Table 2 is inferred from the adjacent Table 5.
- **zheng2026rlcraftax:** the drawn FLOPs-per-frame curves differ from the paper's own Table 2 predictions by up to about 9%, because Table 1 rounds the constants. This is noted, not corrected.

## Per-source results

Sources in batch order.

### deepseek2025r1
- `laws[1].stats.{r1_pass1_percent, r1_pass64_percent, r1_majority_vote_percent}.locator.ref`: "Supplementary (limitations of long reasoning)" -> "Supplementary E.4 (An Analysis on CoT Length)" (minor). Source: "DeepSeek-R1's Pass@64 score on AIME 2024 is 90.0%, significantly higher than its Pass@1 score of 79.8%" (v2, Supp. E.4, just before E.5).
- `caveats[1].text`: "compute per step is not stated in FLOPs" -> "training compute is given only as GPU hours and rental cost (Supplementary, "Training Cost"), not in FLOPs" (minor; the old text implied no compute figure exists). Source: "Training Costs DeepSeek-R1-Zero SFT data creation DeepSeek-R1 Total in H800 GPU Hours 101K 5K 41K 147K" (Supp. B.4.4, Table 7).
- Checked, unchanged: 15.6 -> 77.9, 86.7 (self-consistency), 10,400 steps, 8.2k switch, 32 questions/step (Sec. 2 and R1-Zero training details); the earlier-version caveat holds (v1 reports "from an initial 15.6% to an impressive 71.0%"); vendor_reported true.

### xai2025grok4
- `laws[0].setup.metric` and `y.label`: now state that the chart is titled for Python and Internet tools and has a no-tool series and a with-tool series. Source: chart "Performance over training", subtitle "Text-only subset with Python and Internet tools", series "No tool" / "With tool" (page chart data). (minor, m23)
- `setup.compute_unit`: adds that the chart data embedded in the page give only ordinal x positions (the atlas's reading of the page source). (minor)
- Checked and unchanged: 200,000 GPUs, 6x, "over an order of magnitude more compute than had been used previously", the quote, and `vendor_reported: true`.

### kimi2025k15
No change. Checked 128k RL context, 77.5 AIME, 96.2 MATH 500, 94th percentile Codeforces, 74.9 MathVista, 60.8 short-CoT AIME (abstract, Table 2/3), the quote in context (Sec. 1), "mid-sized"/"much smaller model" caveat (Sec. 3.3, Fig. 5 caption), CC BY-NC-ND single quote, vendor_reported true.

### liu2025prorl
- `laws[0].stats`: added `math_gain_percent_sec34` 15.7, `coding_gain_percent_sec34` 14.4, `stem_gain_percent_sec34` 25.9, `instruction_following_gain_percent_sec34` 22.0 (Sec. 3.4). Source: "our model consistently outperforms the base model across benchmarks, showing an average improvement of 15.7%" (Sec. 3.4); the introduction gives 14.7/13.9/25.1/18.1 for the same comparison (Sec. 1, Figure 1 right).
- `caveats`: new caveat (minor, report-don't-correct) that the paper prints two different sets of gains, and, marked as atlas inference, that the gains are absolute percentage points. Source: Table 3 "GPQA ... DeepSeek-R1-Distill-Qwen-1.5B 15.86 44.05 ... Nemotron-Research-Reasoning-Qwen-1.5B 41.78 66.02" (41.78-15.86 = 25.9; 66.02-44.05 = 22.0).
- `laws[0].y.unit`: "%" -> "percentage points"; `setup.metric_unit`: "percent" -> "percentage points (the paper writes "%"; ... atlas inference)" (minor).
- Checked, unchanged: dispute note (Sec. 1: "overreliance on specialized domains like mathematics" and "premature termination of RL training"), quote, single 1.5B model limitation, pass@128 declines on math ("decreased or unchanged reasoning capacity", Sec. 4.2), 16 samples for pass@1, GPQA Diamond curated subset. vendor_reported left false (NVIDIA research paper on a released research checkpoint, not a product claim).
- Doubts: the paper does not say which of its two sets is authoritative; the atlas keeps the introduction set in prose.

### yue2025rlvr
No change. Checked every Table 3 and Table 4 value (Omni-MATH-Test pass@1/pass@256 by algorithm and by GRPO step, MATH500 base and step-450), Table 2 (63.3/13.3/0.0/23.3 on AIME24 k=1024; 92.4/3.6/1.0/3.0 on MATH500 k=128), the three quotes in context (Fig. 1 caption, Sec. 3.1, App. C.7), the manual-CoT caveat (Sec. 2.2 "we manually check the correctness of CoT for a subset"), CC BY 4.0.
- Doubts: Table 2 does not name the base-model size; Qwen2.5-7B is inferred from the adjacent Table 5 (Qwen2.5-7B-Base indices).

### hilton2023
- `laws[coinrun-easy, starpilot-easy].x.fit_range` (shared `&procgen_n`): none -> [19408, 9936896] parameters. Source: "we varied the total number of parameters from 1/64 of the default to 8 times the default" (Sec. 3.1), with "1242112w^{2} parameters" at w = 1 (App. D). (major: stated range missing)
- `laws[coinrun-easy, starpilot-easy].other_inputs.E.fit_range` (shared `&procgen_e`): none -> [3.0e6, 2.0e8] interactions. Source: "exclude the first 3 million environment interactions for Procgen" (App. A); "trained for 200 million environment interactions" (Sec. 3.1). (minor)
- `laws[dota2].x.fit_range`: none -> [512, 134217728]; `plot_range` upper 1.3e8 -> 1.4e8 so the display covers it. Source: "sizes of the embedding and hidden state varying from 8 to 4096" (Sec. 3.2); "we count 8s^{2} parameters" (App. D). (major)
- `laws[dota2].other_inputs.E.fit_range`: none -> [2.0e9, 8.26e10]. Source: "the first 2 billion environment interactions for Dota 2" (App. A); "trained for between 13.6 billion and 82.6 billion environment interactions" (Sec. 3.2). (minor)
- `laws[mnist-h1].x.fit_range`: none -> [61700, 31590400]. Source: "varying total number of parameters from 1/64 of the default to 8 times the default" (Sec. 3.3), with "3948800w^{2} parameters" at w = 1 (App. D). (major)
- `laws[mnist-h1].other_inputs.E.fit_range`: none -> [4194304, 33554432] (2^22 to 2^25). Source: "these constants are for the late period of training ( 2^{22} - 2^{25} environment interactions)" (App. E.4). (minor)
- `setup.notes` of the Procgen, Dota and MNIST laws: add how each range was derived and that the App. D width-multiplier list implies a larger largest model. (minor)
- Checked and correct: Eq. 1 matches form `hilton_intrinsic` exactly (I^-beta = (N_c/N)^alpha_N + (E_c/E)^alpha_E, N on x, E as slider, I in parameters x interactions); all constants in App. E.1, E.3, E.4 rows; Lemma 1 relation in the prose; the nine optimal-size exponents; caveats (snapshots of single runs, "conclusions that depend on the precise fitted values ... can[not] be drawn with confidence", long-horizon underestimates); "only one random seed" for Dota.
- Doubts: Sec. 3 says the largest model is eight times the default, but App. D lists width multipliers up to 2^2.5 (32 times the default parameters). I used the narrower text statement (and noted it), so the top of the drawn range may be dashed where data existed. `param_def: non-embedding` is a loose label for "only the scaled part of the network" (notes explain).

### you2025reasoning
- `explain.layman`: "Epoch AI estimates that ... was still much cheaper" -> "An Epoch AI researcher estimates, in a post that states it does not necessarily reflect the views of Epoch AI as a whole, that ... was still cheaper" (minor; same issue as review m12, and "much" overstated "probably not many orders of magnitude behind"). Source: "These posts solely represent the views of the authors, and do not necessarily reflect the views of Epoch AI as a whole." (header).
- Checked, unchanged: 10x o1 to o3, ~6e23 FLOP and ~20% (Erdil estimate), ~1e23 FLOP Nemotron Ultra, >1e26 frontier, ~4x per year; the chart caveat (the x-axis "likely shows reasoning training compute", Figure 2 discussion).

### denain2026
- `caveats[0]`: restores the dropped hedge and adds "might slow down". Source: "The fast cost reductions we observe might partly be an artifact of measuring capabilities through benchmarks" (text). (minor, m11)
- `disputes[0].note`: "too thin to support it" -> both claims "may be overstated". The evidence is thin, read off few points of a chart without axis numbers, and RL efficiency has likely improved since o1 and o3. Source: "the RL scaling data is thin, and there's likely been substantial compute efficiency progress in RL since o1 and o3" (text). (minor, overclaim)
- `explain.layman`: "more expensive forever" -> "every later use of the model more expensive". Source: "Toby Ord argues that RL scaling primarily increases inference costs, creating a persistent economic burden." (summary). (minor)
- `explain.expert`: "the author estimates a ... annual decline" -> "puts the trend at very roughly a ... cost reduction per year". Source: "the trend seems to be very roughly a 5-10x cost reduction per year" (text). (minor)
- Checked and unchanged: 27%, about 43 million and 5 million tokens, 3x, 5–10x, the CC BY license, both quotes, and not vendor-reported.

### tan2025rlpost
- `caveats[2].text`: prefixed "Atlas inference, not stated by the authors, from Table 6 -" (minor; the plateau-uncertainty reading is the atlas's, the paper says only "All fits achieve R^{2}>0.99").
- `laws[7].setup.notes` (holdout-test-loss): added that the standard errors are consistent with the repeated runs per configuration (atlas inference). Source: "each configuration is repeated three times for both base and instruct models" (Sec. 3); Table 5 SEM = Std/sqrt(3), e.g. 0.0082 -> 0.0048.
- Checked, unchanged: all seven Table 6 (K_max, N_0, R^2) triples, Eq. 1/2/6/8 form and N in billions (k(N0) = K_max/2), fit ranges [0.5, 72] intra, [0.5, 32] inter (Sec. 2: "fitted on 0.5B-32B and extrapolated on 72B"), [1, 70] Llama (Sec. 3.3 "1B to 70B"), all 14 Table 5 points, binary reward and single 500-problem in-domain holdout set (Sec. 2), App. C.2 slope identity under C = N D phi.

### cheng2026isocompute
- `explain.expert`: "under a fixed batch size the optimum shifts from more problems at low budgets to more rollouts at high budgets" -> "on easy problems under a fixed total batch size the optimum shifts from more problems per batch towards more rollouts per problem as the number of sequential update steps grows, while on hard problems this trend is less consistent" (minor overgeneralisation). Source: "Compute-optimal allocation shifts from B_p to n under a fixed total batch size constraint on easy set." (Fig. 9); "On the Hard set, however, the scaling behavior is less consistent." (Sec. 4.2).
- `caveats[0].text`: "monotonic fits ... rather than from a closed-form law with published constants" -> "monotonic (sigmoid) fits ...; the fitted constants are shown only in figures and not printed in the text" (minor; the paper does fit sigmoids). Source: "n^{*}(C) increases monotonically with compute and is well-fit by a sigmoid trend in log n versus log C" (App., Fig. 21-22 discussion).
- Checked, unchanged: the three abstract quotes; record-breaking-point method (Sec. 4, Fig. 5).

### zheng2026rlcraftax
- `laws[elo-starpilot, elo-craftax].x.fit_range` (shared `&compute` anchor): none -> [1e15, 1e17]. The display `plot_range` [1e15, 1e19] is kept, so the stretch up to the hero runs is drawn as extrapolation. Source: "In both Starpilot and Craftax, the laws fit the data in [1e15,1e17] well and predict the Elo at 1e18 accurately" (Sec. 4.3). (major, review M3)
- `y.label` (shared `&elo`): "Compute-optimal Elo" -> "Compute-optimal Elo (relative to the random policy, within each environment's league)".
  - `setup.metric_unit` now names the random-policy anchor and the separate league per environment.
  - `setup.notes` now says that Elo levels cannot be compared between the two environments; only the slopes can.
  - Source: "To anchor it, we subtract every agent's Elo by the Elo of the random policy post hoc." (Sec. 3.3). (minor, M3/M14)
- `laws[fpf-craftax].fit_method`: "the smallest budget was excluded because of a non-monotonic model-size trend (Sec. 4.1, 4.4)" -> fitted on the same budgets as Starpilot. The smallest-budget exclusion applied only to the Craftax batch-size and learning-rate laws.
  - Source: "In Craftax, 1e14 FLOPs was excluded from the power law fitting because we observed a violation of monotonic model size scaling" (Sec. 4.1, hyperparameter laws).
  - Source: "We fitted a power law in the form of Eq. 3 using data between 1e15 and 1e17 FLOPs" (Sec. 4.2). (minor, m14 i)
- `laws[fpf-*].setup.notes` (shared `&setup_fpf`): the range written out in words is removed, because it is now in `fit_range`. A rounding note is added, marked as an atlas computation (minor, m14 iii):
  - 5.3·(1e18)^0.44 = 4.41e8 against the Table 2 prediction of 4.85e8 (−9%).
  - 0.53·(1e18)^0.43 = 2.91e7 against 2.73e7 (+7%).
  - The Elo constants reproduce Table 3 to within 1 Elo (1151.5 and 1392.4; 2042.5 and 2266.3), so they need no note.
- `fit_method` (shared `&fit`, Elo laws): now says that the fit uses the isoFLOP parabola optima on the allocation-law budgets, with hyperparameters from the Sec. 4.1 laws. Source: "We used the same data from the previous section to fit a law between C and the Elo score in the form of Eq. 4" (Sec. 4.3). (clarification)
- `caveats[0]`: the clause "the log-linear Elo law cannot continue without bound" is removed. The paper does not say it, yet the caveat cited `self`. It is replaced by the authors' own limitation. Source: "it is fundamentally a relative metric within a closed league of evaluated agents, lacking direct semantic grounding to the underlying task" (Sec. 5). (minor, m14 ii)
- Checked and unchanged:
  - Table 1: a_Elo −3186/−1987, d_Elo 240.97/223.86, a_M 5.3/0.53, d_M 0.44/0.43.
  - Table 2 errors +31% and +3%; Table 3: 1392.5/1312.3 and 2266.8/2185.9.
  - The three CC BY quotes, in context.
  - Form `elo_log10_compute` = Eq. 4, with C in FLOPs on x.
  - The overview tile note on separate Elo pools is already present in `data/overview.yaml`.

### rybkin2025
- `caveats[0]`: one caveat citing self, including "networks far smaller than language models ... transfer ... to large models is untested" (not in the paper) -> split into a source-attributed caveat (model size treated as a constant and listed as an open question; coefficients fixed to medians) and a caveat marked "Atlas inference, not stated by the authors". Source: "Our study does not optimize over the model size and treats it as a constant" (Sec. 4); "We do not focus on optimal tradeoff between mode[l size]" (Sec. 7). (minor)
- `laws[utd-fits-gym].setup.notes`: none -> the batch-size and learning-rate rules are fitted on four UTD values and extrapolated to one lower and one higher value. Source: "We fit our models using \sigma\in(1,2,4,8) , and extrapolate to \sigma\in(0.5,16)" (Fig. 6 caption). Not recorded as `fit_range` because the law is stats-only and the data-efficiency stats may use other UTD values. (minor)
- Checked and correct: every Eq. C.1/C.2 value and sign (-0.26, -0.47, 0.45, -0.74, -0.53; -0.30, -0.33, 4.02, -0.69), the stat note "UTD ratio at which the data requirement is twice its minimum" (follows from D_J = D_min(1+(sigma/0.45)^-0.74)), Table 5 errors, agents (SAC on Gym, BRO on DMC), quotes.
- Doubts: Eq. C.1 says "Refer to Table 5 for environment-specific values" but the coefficients are in Table 2 (paper's typo; the atlas already cites Table 2).

### deepseek2025v32
- `explain.layman`: "credits that larger budget for much of the model's improvement in reasoning and tool use" -> "credits that larger budget for the model's gains on reasoning benchmarks" (minor; tool-use gains are credited to the synthesized agentic data). Source: "These performance gains can be attributed to the increased computational resources allocated to RL training." (reasoning results, after Table 3).
- Checked, unchanged: "exceeding 10% of the pre-training cost", "over 1,800 distinct environments and 85,000 complex prompts" (Sec. 1), "consistent performance improvements correlating with extended RL training budget" and the hypothesis sentence; vendor_reported true.

### elkishky2025
No change. Checked all eight ratings and the percentile against Sec. 2.1, 3.3 and 4.1 ("1258 (62nd percentile) - up from gpt-4o's 808", "1807", "2092", "2214", "2724 (99.8th percentile)"), the claim that o3 needs no hand-crafted strategy (abstract), simulated contests (App. B), and `vendor_reported: true`.

### gao2024sae
No change. Checked Eq. 3 and its six constants with signs (Sec. 3.1.4) against form `sae_joint_latents_sparsity`, n on x and k as slider, normalized MSE definition (Sec. 2.1), layer five sixths of the way into GPT-4 (Sec. 2.1), tokens-to-convergence exponents (Sec. 3.1.2), 7% dead latents (Sec. 2.4), quotes and caveats. The text does not state the n and k ranges of the joint fit (Fig. 1 only), so no fit range was added.

### caballero2022
- `caveats[0]`: "only once training runs close to the break are included" -> only once the fit included runs well beyond the break. Even in a noiseless simulation, runs up to the break itself were needed. The caveat adds the paper's implications 1 and 2: a sharp break beyond the largest fitted point cannot currently be extrapolated.
  - Source: "at least 720, and the break ... happens at around training dataset size of 415" (Sec. 6).
  - Source: "at least 415, which is very close to the break" (Sec. 6, noiseless simulation). (minor, m6)
- `laws[0].stats.addition_min_dataset_size.note` and `explain.layman`:
  - Note: "smallest training-set size that must be included" -> runs at least this large had to be included, well past the break.
  - Layman: "sudden jumps remain unpredictable until they start" -> "a sudden change of slope cannot be extrapolated until the fit includes runs from around or past it".
  - Same excerpts as above. (minor)
- Checked and unchanged:
  - Table 2 (69.44, 13.89, 75) and the RMSLE metric.
  - The M1–M4 numbers, which came from correspondence with Alabdulmohsin et al.
  - The Eq. 1 description, including the meaning of the sharpness f_i ("smaller ... values of f_i yield a sharper break").
  - Both quotes.

### sorscher2022
- `laws[0].y.label`: "Test accuracy" -> "ImageNet top-5 validation accuracy". Source: "Comparing top-5 performance on ImageNet ... training on 80% of ImageNet approximates training on 100%" (Fig. 3 caption, BC panels). Minor.
- `laws[0].setup.metric`: "test accuracy after training on a pruned dataset" -> "top-5 validation accuracy of a ResNet-50 trained on the pruned dataset". Source: "Benchmark table of pruning results (top-5 ImageNet validation accuracy) ... Values for ResNet-50 trained with VISSL" (App. Table 1). Minor.
- Checked: stat 20 (Sec. 7, "discard 20% of ImageNet without sacrificing performance"), quote in context, caveat ("An imperfect pruning metric yields a cross over from exponential to power law scaling", section heading in Sec. 3), notes, prose. No form, so no fit range.

### wei2022
- `laws[0].setup.metric`: "smallest model scale at which performance is clearly above random" -> adds "(few-shot prompting), or at which an augmented prompting or finetuning strategy starts to beat the baseline without it". Source: "If a technique shows no improvement or is harmful when compared to the baseline of not using the technique until applied to a model of a large-enough scale" (Sec. 4). Minor (half the points are augmented strategies, whose emergence criterion is not "above random").
- `laws[0].setup.notes`: "emergence thresholds depend on the models that happened to be evaluated" -> "The authors state that the emergence scale is not an immutable property of an ability." Source: "depends on a number of factors and is not an immutable property of the ability" (Sec. 2). Minor.
- `caveats[2]`: atlas reasoning cited as `self` -> now states the authors' own point (scale can shift, e.g. with higher-quality data) and marks the "depends on which sizes were evaluated" part as "Atlas inference". Source: "emergence may occur with less training compute or fewer model parameters for models trained on higher-quality data" (Sec. 2). Minor.
- Checked: all 13 Table 1 points (FLOPs, parameters, model family) against the Table 1 text; both quotes; caveats citing ruan2024 and schaeffer2023 exist. No form.

### schaeffer2023
- `disputes[0].note`: "Argues that the emergent abilities catalogued there arise from ..." -> "Argues that previously claimed emergent abilities, including those catalogued there, may be a mirage created by ...". Source: "previously claimed emergent abilities in [3, 8, 28, 33] might likely be a mirage induced by researcher analyses" (Sec. 7). Minor (hedge dropped).
- `caveats[0]`: "it does not show that no capability can ever change sharply ... the meta-analysis covers BIG-Bench and one model family's arithmetic" -> attributes the disclaimer to the authors and separates the direct tests (InstructGPT/GPT-3 arithmetic) from the BIG-Bench meta-analysis. Source: "nothing in this paper should be interpreted as claiming that large language models cannot display emergent abilities" (Sec. 7). Minor.
- `laws[0].stats.bigbench_metrics_total.note`: added "The text calls these the preferred metrics in BIG-Bench." Source: "of the 39 preferred metrics in BIG-Bench, at most 5 display emergence" (Sec. 4). Minor.
- Checked: 5, 39, 4, >92% (Fig. 5 caption); quote; expert prose (Token Edit Distance on fixed InstructGPT/GPT-3 outputs, Fig. 3; resolution, Fig. 4).

### lourie2025
No change. Checked 46 tasks, 18 tasks, 39% (Fig. 1 caption, Sec. 4), quote 2 is in Sec. 3 "Scaling Laws Are Specific to the Data", caveat and prose.

### li2025misfitting
No change. Checked all eight Table 1 counts (51, 45, 40, 36, 29, 28, 19, 17), both quotes, caveat.

### sengupta2025upscale
No change. Checked 45 papers, 22 (48.9%), 29 (64.4%), 27 (60%) (App. C and Table 11 caption), quotes, taxonomy description (Table 2, App. B incl. RL), criticisms section (Sec. 4).
Doubts: "groups scaling laws by architecture, modality, inference, efficiency, data and RL" follows App. B section titles rather than the Table 2 taxonomy; acceptable.

### gema2025inverse
- `caveats[1]`: "...so the results show that inverse scaling exists, not how common it is" (cited as `self`) -> the design statement is attributed to the authors and the conclusion is marked "Atlas inference, not stated by the authors". Source: "five main tasks designed to identify conditions that trigger inverse scaling in test-time compute" (Sec. 4). Minor.
- Checked: >2% accuracy and >0.05 RMSE thresholds with non-overlapping CIs (Table 1 caption); three repetitions per budget (controlled) and five (natural) (Sec. 3); both quotes in context; failure modes by model family (abstract); agarwal2025tts exists.

### gao2022overopt
- `laws[0].setup.param_def`: total -> unknown. Source: "our proxy RMs vary from 3M to 3B parameters" (Sec. 2.1); the paper does not say whether counts are total or non-embedding. Minor.
- `explain.expert`: added "a result the authors note may be sensitive to hyperparameters" to the KL-penalty sentence. Source: "we have seen some evidence that this result could be particularly sensitive to hyperparameters" (Sec. 3.6). Minor.
- Checked forms against the boxed equations: d := sqrt(KL(pi || pi_init)); R_bon(d) = d(alpha_bon - beta_bon d); R_RL(d) = d(alpha_RL - beta_RL log d); R(0) := 0; RL form "likely does not hold near the origin, as it has infinite slope there" (Sec. 3). x label sqrt(nats) is correct. Stats n=1,000 / ~6 nats, n=60,000 / ~10 nats (Sec. 3.1), policy 1.2B and 90,000 comparisons (Sec. 3.2), ~2,000 comparisons (Sec. 3.3), alpha_RL held constant across RM sizes (Sec. 3.2). Coefficients are figure-only, so no constants or fit ranges can be recorded (catalog entry, no form drawn).

### ord2025rlineff
- `caveats[0]`: "about one bit of reward per episode" -> "at most one bit of information per episode". Source: "they were gaining less than 1 bit of information per 10,000 tokens, or 0.0001 bits per token generated" (text). (minor)
- Checked and unchanged: 1,000 to 1,000,000, more than 10,000 tokens, 0.0001 bits, and the quote.

### cemri2025mast
- `explain.expert`: "It documents failure modes that can keep additional agents from improving results." -> "The authors motivate the taxonomy by the small gains of multi-agent systems over single-agent frameworks and simple baselines such as best-of-N sampling." Source: "their performance gains often remain minimal compared to single-agent frameworks [18] or simple baselines like best-of-N sampling" (Sec. 1). Minor (the causal link to agent count was the atlas's).
- Checked: 1642 traces (Sec. 3), 7 frameworks, 14 modes, 3 categories, kappa 0.88 (abstract), LLM annotator kappa 0.77 (Sec. 1, Table 2), +9.4% ChatDev (Sec. 1), caveat ("we do not claim it covers every potential failure pattern", Sec. 1), quote.

### nguyen2026horizons
- `laws[0].stats.task_families.locator`: Sec. 2.2 -> Sec. 2.4.2. Source: "we split the 79 task families into 5 approximately equally sized folds" (Sec. 2.4.2). (minor, m20)
- `explain.expert`: "improves every cross-validated proper scoring rule" -> both models beat a shared-slope logistic baseline in point estimate on every metric. Much of the gain comes from AIs whose horizons fall in the flat region.
  - Source: "the point estimates for our methods dominate the baseline on all metrics" (Sec. 2.5).
  - Source: "a large amount of the gain in the metrics was due to improvement in estimates for AIs with time horizons of 2-15 min" (Sec. 2.5). (minor, m20)
- `laws[0].y`: "AI difficulty (spline)", unit "logit scale" -> "AI difficulty (time-to-difficulty conversion)", unit "standardized units (scale arbitrary up to an affine map)". Source: "The AI difficulty scale is arbitrary up to affine reparametrization, so we plot in standardized units." (Fig. 1d caption). (minor)
- `explain.layman`: "some jumps ... are much easier than they look" -> a jump inside the flat range is much easier than a jump of the same ratio elsewhere. Source: "a time-horizon jump from 3 min to 30 min is much easier than one from 30 min to 5 hours despite the same multiplier" (abstract). (minor)
- Checked and unchanged:
  - 228 tasks, 26 AIs, 2–30 min, and the quote.
  - The caveat. Source: release dates "are used nowhere in the model ... we do not challenge it here" (Sec. 2.1).

### villalobos2023
- `explain.expert`: "recommends the estimator of Alabdulmohsin et al. or broken neural scaling laws" -> "suggests that ... seemed the best options at the time". Source: "either the M4 estimator or the BNSL estimator introduced below seem to be the best options right now" (Executive summary). Minor.
- `caveats[0]`: date-based reasoning cited only as `self` -> marked "Atlas note, from the publication dates rather than a statement of the review"; cites [self, besiroglu2024]. Source: page dated "Jan. 26, 2023" (header). Minor.
- Checked: both quotes (Executive summary), date, CC BY license line, author; not vendor-reported (literature review).

### khatri2025scalerl
- `laws[scalerl-bs2048].x.fit_range`: none -> [1500, 50000] GPU-hours (display `plot_range` kept). Source: "in the 100k GPU-hour run on the 8B dense model, fitting over (1.5k,50k) gives B=1.70 , A=0.645" (App. A.7); matches the Table 1 row ScaleRL-bs2048 (B 1.70, A 0.645), and Sec. 5: "moving to batch size of 2048 prompts ... yielded a fit that extrapolated from up to 50k GPU hours to the final 100k point". (major: stated range missing, curve drawn without one)
- `laws[scalerl-bs2048].summary`: "Variant with a larger batch size, slower at first but with a higher asymptote." -> adds "this is the long dense-model run whose fit is extrapolated to the end of training." Same excerpts. (minor)
- `laws[scalerl-scout].x.fit_range`: none -> [1500, 16000] GPU-hours. Source: "fit a sigmoid curve ... up to 50k (and 16k) GPU hours and extrapolate to 100k (and 45k) on the 8B (Scout MoE)" (Fig. 1 caption); lower end from "Unless noted otherwise, all our scaling fits begin after ~ 1.5k GPU hours" (Sec. 2.1). (major)
- `laws[*].setup.notes` (shared `&setup`): adds that fits begin after an initial low-compute phase and, for the Section 5 runs, end at half of each run's target budget; the end of the window is stated in the text only for the bs2048 and Scout runs, so no fit range is recorded for the others. Source: "fitting the saturating power-law in eq. 1 early in training for each setting (precisely, half the target budget)" (Sec. 5). (minor)
- `laws[*].fit_method` (shared `&fit`): locator "Sec. 2" -> "Sec. 2.1", adds "end at half the target budget (Sec. 5)". Same excerpts. (minor)
- `laws[scalerl-mathcode-code].setup`: was the shared setup with eval set "held-out prompts from the Polaris math dataset" -> own setup: code validation set of the joint run, composition not described, code training data from Deepcoder; `y.label` "Mean pass rate on held-out code prompts" -> "Mean pass rate on the code validation set". Source: "We report both the code and math validation set performance on the joint math+code RL run" (Fig. 11); "additionally using the Deepcoder dataset ... for runs with both math and code" (App. A.3). (minor: wrong eval set attached to a law)
- `caveats[4]`: "different fit windows move it by about the reported error margin, which is comparable to the differences between several recipe variants" -> "the authors report that refitting over different compute windows keeps the parameters within the reported error margin", plus a new caveat marked "Atlas inference, not stated by the authors" for the comparison with the generations-per-prompt variants. Source: "Across these regimes, parameter values remain within the expected error margin" (App. A.7). (minor: overstatement and unattributed inference)
- `explain.layman`: "predicted from a small fraction of the full run" -> "predicted from the first part of a run". Source: fits use "half the target budget" (Sec. 5); "fit the sigmoidal curve up to 8000 GPU-hours and extrapolate to 16000 GPU-hours" (Sec. 4). (minor overclaim)
- Checked and correct: all 30 Table 1 constants (App. A.13), Eq. 1 against form `sigmoid_saturating` (R_0 + (A-R_0)/(1+(C_mid/C)^B), C in GPU-hours on x), fit-window stats and the 0.02 margin (App. A.7, three runs at batch 768), quotes in context, eval set (1,000 held-out Polaris-53k prompts, mean@16).
- Doubts: the Table 1 row "ScaleRL" (A 0.610) is not identified in the text with a specific run or fit window; the Scout lower end relies on the general "unless noted otherwise" rule.

### ord2025rlscale
- `explain.layman`: "about half as much per step of compute" -> each order of magnitude of extra RL compute improved the model about half as much as an order of magnitude of extra thinking, so RL needs twice as many orders of magnitude. Source: "the slope of the RL-scaling trend is half as large, which means that it requires twice as many orders of magnitude" (text). (minor, m21)
- `caveats[0]`: the minor-tick reading was attributed to `openai2024o1`. It is now marked as an atlas inference from the atlas's own digitization, cites `[self, openai2024o1]`, and gives the span through a template.
  - Atlas check: under the base-ten minor-tick assumption (`digitize/openai2024o1/compute.yaml`), the digitized points span 1.88 decades in the training panel and 1.63 in the test-time panel.
  - Source (Ord): "covering almost exactly two orders of magnitude of scaling (100x)" (text). (minor, m21)
- Checked and unchanged: the 33→66, 20→80, 10,000x and 100x stats, and the quote.

### ord2025logx
- `explain.expert`: adds Ord's central claim that the published charts cannot tell o1's scaling apart from brute force, and his hedged guess that o1 does better. Source: "it is hard to distinguish o1's scaling from brute force scaling just from looking at a log-x chart" (Brute force). (minor, omission)
- Checked and unchanged: the quote, the date (21 January 2025) and the org (Forethought).
