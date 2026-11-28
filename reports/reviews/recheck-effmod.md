# Semantic re-check of the `effmod` batch (after review 1)

**Date:** 2026-11-28. **Trigger:** review 1 (`reports/reviews/review-1.md`) found meaning errors in this batch (C1, M2, M4, M6, m5, m8, m10, m13, m18, m22). Under protocol §5 every source of the batch was re-read for meaning, not only for strings.

**Method.** For each of the 24 sources, every constant, stat, axis, range, quote and prose field was compared with the source text through `uv run atlas grep` (same normalized text as verification). Checks: (a) constant attached to the right symbol, sign, table/equation and locator; (b) form, variable definitions, units and the input on x; (c) fit ranges wherever the paper states the range of its data; (d) stat meanings; (e) prose that overclaims or presents an atlas inference as the source's; (f) quotes in context. Every drawable law was then evaluated at the ends of its range (fit range, else display range) with its other inputs at their defaults and fit-range ends (script in the session scratchpad; the numbers quoted below come from that run).

**Result.**
- 21 of 24 sources changed. No change: liang2024dit, zhai2021vit, openai2024sora.
- Review findings fixed: 1 critical (C1), 3 major (M2, M4, M6), 6 minor (m5, m8, m10, m13, m18, m22).
- New errors found by this re-check: 4 major and about 20 minor (listed per source below). The new major ones:
  - aghajanyan2023: the fit range was wrong.
  - aghajanyan2023: the y quantity was misread (see the source entry).
  - ludziejewski2025: N_act includes the embeddings, which the label did not say.
  - cheng2024protein: the prose contradicted the paper's allocation finding.
- One inconsistency inside a source is now flagged: the sign of Wukong's printed exponent.
- Fit ranges: 10 range fields added, covering 11 laws, and 2 corrected (krajewski2024 dense D; aghajanyan2023 N, 7 laws). Two display-only ranges were changed (hernandez2021, cherti2022).
- `uv run atlas build` passes. `uv run atlas verify --source <21 changed ids> --no-save` reports `0 failing items, 0 metadata problems`.

**Needs a maintainer edit outside this batch** (`data/overview.yaml`, not editable here):
1. **Krajewski tile.** Add a note that x is total non-embedding parameters, so the two curves compare equal *total* parameters. On that axis the dense fit lies below the MoE fit, as the paper says. The dense curve is now dashed beyond its own data.
2. **Aghajanyan tile.** The current note says that evaluated literally the constants give implausibly high losses, and that the units are unstated. Both are superseded. Suggested replacement: "Each modality has its own tokens; compare slopes, not heights. The curves show perplexity (the exponential of the loss), the quantity the Table 1 constants describe under Eq. 3 (atlas reading)."

---

## Per source

### krajewski2024: changed (C1 critical, M2 major)
- `laws[0].x.label`: "Active parameters" -> "Total non-embedding parameters (excluding router)". Source: "granularity G , total number of non-embedding parameters N , and number of training tokens D" (Sec. 5).
- `laws[0].x`: `plot_range [1e8, 1e10]` -> `fit_range [1.29e8, 3.7e9]`. Source: "training models with sizes ranging from 129M to 3.7B parameters across different training durations, from 16B to 130B tokens" (Sec. 5).
- `setup.param_def`: active -> total.
- `setup.notes`: rewritten. The old text said the compute-optimal N refers to active parameters. The new text says N is total non-embedding parameters, excluding the router. Source: "the following formula for the total number of parameters, N=d_model^2 * (8E+4) * n_blocks" (Sec. 6.1).
- Numerical check: with N as the total, Eq. 9 reproduces Table 2 to within 0.02 (64x1B, G=16: 2.471 against 2.491).
- `laws[1]` (dense), `x.label`: Parameters -> Non-embedding parameters.
- `laws[1].x`: `plot_range [1e8, 1e10]` -> `fit_range [3e6, 8.5e7]`.
- `laws[1].other_inputs.D.fit_range`: [1.6e10, 1.3e11] -> [1.6e10, 6.6e10]; default 1.3e11 -> 6.6e10.
- `laws[1].setup.param_def`: unknown -> non-embedding. A note was added that the irreducible term is shared with the MoE fit. Source: "Table 4: Architecture and training variants (dense models). #parameters (nonemb) … 3M … 85M … 16B, 24B, 33B, 66B" (App. A).
- `laws[2].x.label` (fit quality): changed to match `laws[0]`.
- Caveat added: at equal total parameters the dense fit predicts lower loss, and the paper's comparison is at equal compute. Source: "dense models α=-0.126 scales better with a total number of parameters than the MoE counterpart" (Sec. 5.5).
- Range ends: MoE 3.80 to 2.66 over the corners of N, D and G; dense 4.31 to 3.23. Both plausible.

### zhang2024wukong: changed (M4 major)
- Header comment and `caveats[0]`: "no fitted constants are published" deleted. Source: "(empirically, y=-100+99.56x^{0.00071} )" (Sec. 7.2).
- New law `quality-compute-fit` with stats `c` (-100), `k` (99.56), `a` (0.00071) and `improvement_per_quadrupling_percent` (0.1). Source: "approximately translating to a 0.1% improvement for every quadrupling of complexity" (Sec. 7.2).
- New law, `x.fit_range [0.53, 108]` GFLOP/example: the span of the Wukong rows in Table 5.
- y: "Model quality … unit unknown" -> "Relative LogLoss vs DLRM baseline", unit %. Source: "Relative LogLoss LogLoss improvement relative to a fixed baseline. We opt to use the DLRM with the basic config as the baseline" (Sec. 7.1.2).
- New caveat (atlas inference): with the printed positive exponent the curve rises with compute, but the Wukong rows of Table 5 fall from -0.35 to -0.76 as compute rises from 0.53 to 108 GFLOP. The same constants with exponent -0.00071 reproduce those rows within 0.045; with +0.00071 the largest miss is 0.65. The fit is therefore recorded as stats and not drawn.
- `explain.expert`: now states the fit.

### zhai2024hstu: changed (m22 minor)
- `stats.online_ab_gain_percent`: note added that this is the ranking model's E-Task gain.
- New stat `online_ab_gain_c_task_percent: 4.4`. Source: "GR .4845 .7645 +12.4% +4.4%" (Table 7). Verified as `weak`, because the value is a small decimal.
- `explain.expert`: "improved … by 12.4%" -> "by up to … (E-Task; C-Task …)".
- `caveats[0]` split into two:
  - the reproducibility caveat;
  - the claim that the count "includes embedding parameters", now marked "Atlas inference". The paper does not split the count; it says "better scalability w.r.t. both embedding parameters and non-embedding parameters" (Sec. 4.3).

### ghorbani2021: changed (m10 minor)
- `stats.largest_params_over` note: now says the 3e9 is a total that includes the softmax and embedding parameters. Source: "The total number of parameters includes 98 M parameters representing the softmax and embedding layers" (Tables 1-3).
- `x.label` -> "Parameters (smallest non-embedding, largest total)".
- `explain.layman`: "predict quality" -> "predict the loss".

### busbridge2025: changed (M6 major, m5 minor)
- `quotes[0]`: "a teacher also requires training, supervised learning is generally preferable" -> "distillation outperforms supervised learning up to a compute level that scales predictably with student size" (abstract). The condition is kept in `explain`.
- `fit_method`: "Least squares …" -> Huber (delta = 1e-4) on log-loss residuals, L-BFGS-B over an initialization grid, bootstrap. Source: "Huber_δ(log L(N,D;A,B,E,α,β)-L^(i)) (45) with a Huber δ=10^{-4} … grid of L-BFGS-B initializations" (App. F.1).
- `caveats[2]`: no longer claims the paper explains the exponent differences. It now says the lower irreducible loss is attributed to μP only as a suspicion, and marks the non-comparability of the exponents as atlas inference. Source: "our irreducible error term is lower than the one in Hoffmann et al. (2022) . We suspect this is due to our use of μP" (App. F.3).
- `caveats[0]`: adds that C4 is repeated in the largest token runs. Source: "for our larger token runs, data has been repeated" (limitations list).
- `explain.expert`: "used more efficiently" -> the data exponent is larger, inside different outer exponents (atlas comparison).
- Range ends: supervised 2.66 to 2.18 at D = 2e10. Distillation: at L_T = 1.6 the student loss is 2.26 at N_S = 1e9, below the supervised 2.38; at L_T = 3.2 it equals L_T (the weak-teacher limit). Plausible.

### tian2025ling: changed (m8 minor)
- Allocation params `k`, `a` (4 laws): locator `figure "Figure 4 (a/b)"` -> `table "Table 1, Dense/MoE"`. Source: "Table 1 : Scaling law parameters for compute-optimal allocation of model scale ( M^opt ) and data size ( D^opt )".
- x (shared anchor, 4 laws): `plot_range [1e18, 1e23]` -> `fit_range [3e17, 3e20]`.
  - Source: "we performed a hyperparameter search across a compute range of 3e17 to 3e20 FLOPs" (Sec. 2.2).
  - Source: "we analyze loss trajectories across FLOPs budgets from hyperparameter scaling experiments" (Sec. 2.3).
  - **Correction to review 1:** the sentence "after fitting them on data up to 1e20 FLOPs" refers to the *hyperparameter* laws of Sec. 2.2, not to the allocation laws. The allocation fits' own range is not stated separately; the notes say so.
- x label -> "Compute C = M x D (Eq. 2)".
- y unit: adds "(single forward pass)".
- `flop_convention`: rewritten to state C = M·D.
- New caveat: Eq. 2 counts C with a per-forward-pass M. The Table 1 constants satisfy M_opt·D_opt ≈ C (0.999 for dense, 1.000 for MoE), whereas the appendix uses "C_train ~ 3 * C_fwd". Marked "Atlas inference": C is about a third of training FLOPs.
- `stats.activation_ratio_percent` (3.1): note added. New stat `trained_activation_ratio_percent: 3.4`. Source: "configured with a granularity G of 12 and an activation ratio A of just 3.4%" (Sec. 5). The validation caveat now states both values.
- Log-base caveat, extended (atlas check): at A = 3.1%, G = 12 and C = 1e22, base-ten logs give EL ≈ 5.4, against the paper's ">7x"; natural logs give EL ≈ 5000. The printed constants do not reproduce the headline prediction under either base.
- `explain.expert`: "put more of the budget into data, with a token exponent" -> smaller model scale and more tokens at equal budget; exponent comparison kept.

### hernandez2021: changed (m13 minor)
- `x.plot_range`: [1e4, 1e8] -> [3e4, 3e7]. That is three decades: the source states "3 orders of magnitude in fine-tuning dataset size" (Fig. 2 caption) without endpoints.
- The new range keeps D_T ≫ D_F at the default N: the multiplier is about 3000× to 11× for text→Python, whereas at the old upper end it fell to 4×. The low-data regime assumes "D_T>>D_F" (footnote to the multiplier discussion after Table 1).
- Note added (atlas computation): at the Figure 1 example (N = 4e7, D_F = 3e5) the Table 1 constants give about 475×, against the caption's "approximately 1000x".

### yu2026weather: changed (m18 minor)
- `explain.layman`: "spending it on more data rather than bigger models" -> "training smaller models for longer rather than making them bigger". Source: "prioritize smaller models trained for longer durations over big models with insufficient training" (Conclusion).
- `caveats[1]`: the "mix data scaling with optimization progress" part is now marked as atlas inference. Source: "D effectively corresponds to training progress measured in samples seen" (scaling-law background section).
- `explain.expert`: "consistent with its exponent" -> "(atlas check)" (10^0.51 = 3.24).

### henighan2020: changed (minor)
- `laws[2].summary`: "smallest of the image models" -> smallest of the pixel-level image models, tied with a VQ fit. Source: "Image 32x32 2.20+(N/6.3 x 10^{1})^{-0.13} … Image VQ 16x16 3.99+(N/2.7 x 10^{4})^{-0.13}" (Table 1).
- `stats.a_language`: note added. Source: "N_opt(C) comes from [ KMH+20 ]" (Table 1 caption).
- Range ends plausible: image 8x8 3.43 to 3.13 nats; video 2.38 to 1.06.
- Model-size ranges are not stated in the text, so the display range stays.

### muennighoff2023: changed (minor)
- `setup.param_def`: unknown -> total. Source: "We calculate model parameters following [ 78 ] , which includes embedding parameters" (App. S).
- `fit_method`: adds Huber on the log-sum-exp form with the other constants fixed (Eq. 16).
- `explain.expert`: "spends extra compute on epochs before parameters" -> "allocates extra compute to epochs faster than to parameters". Source: "suggest scaling compute allocated to epochs faster than to parameters" (Sec. 3.1).
- `caveats[2]`: `self` added to cites.
- Range ends: 2.81 to 2.51 at U_D = 1e10. Plausible.

### clark2022: changed (minor)
- `setup.metric`: "converged validation negative log-likelihood" -> final value after a fixed token budget, treated as converged.
- `caveats[1]`: "trained to convergence" corrected. Source: "despite being trained for 130 billion tokens, not even our smallest models have saturated" (App. F).
- `setup.notes`: adds that the values hold only at the token count used. Source: "all values are only valid at the specific token count all models were trained at: 130B" (Sec. 5).
- `fit_method`: "Least squares …" (not stated in the paper) -> "best of repeated solutions provided by the L-BFGS-B algorithm" (Sec. 4.3), with RMSLE reported.
- Base-ten logs confirmed: Eq. 3 defines N_c = 10^{d/-a}, and E=1 s-base at 1.3e9 gives 2.24 against the dense law's 2.22.
- Range ends: 3.19 to 1.98. Plausible.

### ludziejewski2025: changed (one major, minor)
- **Major:** x label "Active parameters" -> "Active parameters (including embeddings)". Source: "When no additional information is given, N_act and N_total denote respectively active and total parameters, including the embedding and unembedding" (App. A.1).
- x: `plot_range [1e7, 1e10]` -> `fit_range [7.9e7, 2.7e9]`.
- D: `fit_range [5e8, 8e10]` added.
- E: `fit_range [1, 32]` added.
- Source for the three ranges: the App. E run listing (smallest run "79M 8 … 2.0B, 1.0B, 500M"; largest "2.7B 1"; D up to "80.0B"); and "scaled up to 2.7 B active parameters" (Sec. 1).
- `fit_method`: adds the log-space fit with logsumexp and the down-weighting of runs (App. B).
- `explain.expert`: "which is why" -> "which the paper gives as one reason". Source: "This is one of the reasons why compute-optimal parameter-to-token ratios change with E" (Table 4).
- Range ends: 3.53 to 2.23. Plausible.

### kumar2024: changed (minor)
- `setup.param_def`: unknown -> non-embedding. Source: "N∈[30,60,110,220] million parameters (non-embedding) and D∈[1.5,3,6,13,26] billion tokens" (Sec. 2.3).
- `x.fit_range [3, 16]` bits added. Source: "we pretrain a suite of 465 language models in 3 to 16 bit precisions" (Sec. 1).
- Header and notes: the "no separate data exponent" puzzle is resolved. Source: "we tie α=β so they do not become very different" (App. K).
- `explain.expert`: "independent of compute" now qualified. Source: "this independence ceases to be true if model size is constrained" (Sec. 1).

### cherti2022: changed (minor; display only)
- `x.plot_range`: [1e9, 1e12] -> [1e10, 1e13] GMAC; `x_ref` default 1e10 -> 1e11.
- Atlas computation, since the text gives no range: Table 25 GMAC per sample times samples seen spans about 2.2e10 (B/32 at 3B samples) to 6.5e12 (H/14 at 34B). The old window sat about a decade low. The note says so.

### cuervo2024: changed (minor)
- Speech law: `D.fit_range [4e7, 8.5e9]` added; default 1e10 -> 4e9.
  - Derived (atlas computation) from "D/N∈{2,4,8,10,20,32,64,100}" and "for the model with 85M parameters the maximum number of training tokens corresponds to 0.99 epochs" (Sec. 3.3.2).
  - Only single-epoch runs were used for Eq. 4.
- Unigram law: given its own D input without a range (compressed tokens), plus its own notes.
- Range ends: speech 2.53 to 1.98. Plausible.

### aghajanyan2023: changed (two major, minor)
- **Major, fit range:** `x.fit_range` [8e6, 3e10] -> [8e6, 6.7e9] (7 laws). Source: "We train seven different model sizes, from 8 million to 6.7 billion, on seven different modalities on three different dataset sizes (5B, 10B, 100B)" (Sec. 5.1). The 30B runs test generalization only (Sec. 4.3).
- **Major, y quantity (atlas reading):** y "Loss, cross-entropy per token" -> "Perplexity, the exponential of the per-token loss", unit perplexity.
  - Eq. 3 fits "Huber_{σ=0.03}[LSE(a_j-α_j log N_i, b-β log D_i, e_j)-L_i]" (Sec. 5.1): the log-sum-exp is compared with the loss itself, so the Chinchilla sum equals exp(loss).
  - Evaluated as a loss, the text, image and image-text fits give 18–45, 53–94 and 64–106 nats per token inside the fitted range. All of these exceed ln 2^16 = 11.09, the loss of a uniform guess over the shared vocabulary ("vocab size of 2^{16}", Sec. 4.2).
  - Read as perplexity, the implied losses are 0.5–4.7 nats for all seven fits.
  - The old implausibility caveat is replaced by this explanation. The new caveat warns that code's E = 0.16 is a perplexity floor below one, so it must not be extrapolated.
- `fit_method`: adds sigma = 0.03 and the LSE form.
- `caveats[1]`: "The text constants differ from Chinchilla's" misstated the paper. Source: "Our coefficients for Text are similar to those reported by Chinchilla … This accounts for any differences" (Sec. 5.1). The new text adds an atlas comparison: the printed text exponents are smaller than Chinchilla's.
- `laws[2].summary`: "shallowest exponents of all modalities" was wrong; image-text (0.12, 0.11) is shallower than image (0.13, 0.13).
- `explain.layman`: "images the least" -> "image and image-text data the least".

### baniodeh2025: changed (minor)
- `setup.param_def`: unknown -> non-embedding. Source: "Final losses as a function of the total number of non-embedding parameters" (Fig. 3 caption).
- `setup.metric` / `eval_set`: training cross-entropy -> validation loss. Source: "we plot the final losses on a validation dataset grouped in iso-FLOP bands" (Sec. 4.1).
- Exponents: notes added giving the printed uncertainties. Source: "N_opt∝C^{0.63±0.08} and D_opt∝C^{0.44±0.06}" (Sec. 4.1).
- Caveat: the sum 1.07 exceeds one by less than these uncertainties (atlas check).
- New stats: `models_trained` 84, `smallest_model_params` 9.0e5, `largest_model_params` 1.18e8. Source: "We train 84 models ranging in size from 900K to 118M parameters across seven compute budgets" (Sec. 4.1).
- `fit_method`: now specific (parabola per band, then a power law).

### cheng2024protein: changed (one major, minor)
- **Major:** `explain.expert` said "close to equal scaling" and `laws[1].summary` said "growing almost as fast as model size". Both contradict the source: "Both models demonstrate an increase in the growth of model size that surpasses the growth of training tokens" (Sec. 3.1). Both rewritten.
- `caveats[1]`: the "would misallocate compute" part is now marked as atlas inference.
- Setup notes: adds the stated exclusion rule. Source: "Models were excluded if the estimated data size ( C/(6*N) ) resulted in more than 200B tokens" (Sec. 3.1).
- Range ends plausible: CLM loss 2.69 to 2.24, MLM 2.47 to 1.96.

### liu2025muon: changed (minor)
- `caveats[1]`: marked "Atlas inference".
- The same caveat adds that C's unit is unstated and that FLOPs would give implausibly low losses. At C = 1e20, 2.506·C^-0.052 = 0.23. Source: "LM loss (seqlen=8K) 2.506 x C^{-0.052}" (Table 3).

### zhang2024finetune: changed (minor)
- `stats.max_finetuning_examples_million` note: says the settings table lists one setting above this. Source: "FMT- WMT En-Zh 1M, 2M, 3M, 4M, 5M, 10M, 15M, 20M, 25M" (Table 1b), against "with up to 20M finetuning examples" (Sec. 1).

### lin2024imitation: changed (minor)
- `x.fit_range [1, 32]` added. Source: "we randomly select 2^{m} objects ( m=0,1,2,3,4,5 ) from the pool of 32 for training" (Sec. 4.1); the same holds for environments and pairs.
- Notes: "fitted by linear regression" (not stated) -> "a straight line on log-log axes". Source: "Applying a logarithmic transformation to both Y and X reveals a linear relationship" (Sec. 4.2).

### liang2024dit: no change
Checked:
- Eqs. 7–10 and the fit range 1e17–6e18.
- N_opt·D_opt = 0.168·C ≈ C/6.
- Rectified flow with v-prediction.
- Range ends: N_opt 4.1e6–4.2e7, loss 0.82–0.74, FID 237–91. Plausible.

### zhai2021vit: no change
Checked:
- 90.45 and 84.86.
- The double-saturating description: "we observe 'saturation' at both ends of the compute spectrum" (Sec. 2.2).
- JFT-3B; TPUv3 core-days.

### openai2024sora: no change
Qualitative only. The compute multiples and the caveats are correctly scoped.

---

## Remaining doubts
1. **aghajanyan2023, perplexity reading.** This is an atlas inference. It rests on the literal Eq. 3 and on the vocabulary-entropy bound, against the Table 1 caption's "fit to Equation 2 (Chinchilla Scaling Law)". The site tile note needs the maintainer edit described above.
2. **tian2025ling.**
   - The allocation fit range [3e17, 3e20] is the range of the experiments the fits draw on, not a range the paper states for the fits.
   - The efficiency-leverage constants do not reproduce the headline >7× under either log base.
3. **zhang2024wukong.** The sign of the printed exponent is inferred from Table 5; the figure was not inspected.
4. **cuervo2024 D range and cherti2022 display range.** Both are derived from the stated design (atlas computations), not stated directly.
5. **clark2022 `param_def`.** It stays `unknown`. The Table 4 parameter counts are consistent with non-embedding counts (atlas arithmetic), but the paper does not say so.
6. **busbridge2025 D range.** It is not recorded: the lower end is stated only as "a few billion".
7. **Weak verdicts.** zhai2024hstu `online_ab_gain_c_task_percent` (4.4) verifies only as `weak`, as small decimals do by design.

Last verify log line (after all edits): `2026-11-28 10:52:00,221 INFO    atlas: verification (not saved): 0 failing items, 0 metadata problems`.
