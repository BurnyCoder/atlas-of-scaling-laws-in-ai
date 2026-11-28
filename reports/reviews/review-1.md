# Review 1: adversarial review (NeurIPS-reviewer standard)

**Reviewed:** 2026-11-28. Repository state: commits up to `10daa36`; files changed while the review ran were re-read.
**Scope:**
- Task 1: a seeded random sample of 34 of the 135 sources (25%), read against the source text with `atlas grep`.
- Task 2: the protocol, the analyses A1–A3, the README, the literature and state-of-the-art reviews, the paper's claims, and the site's chart code (`web/src/charts/*`, `web/src/tools/*`, `data/overview.yaml`).

**Method:**
- Each sampled YAML was read in full.
- Each form was checked against the paper's equation.
- Constants, stats, ranges, quotes and prose were compared with `uv run atlas grep` output.
- Laws were evaluated numerically at the ends of their ranges.
- Site claims were checked against the code that draws the charts.
- Severity:
  - **critical:** wrong data, or a misleading claim on the site;
  - **major:** a methodological flaw or a likely error;
  - **minor:** wording or clarity.

## Summary verdict

The pipeline does what it says: quotes and numbers appear in their sources, and in the sample no constant had a wrong digit or sign. The most serious problems are the ones string matching cannot see.

**1. The meaning of a number can be wrong.**
- In one sampled source, `krajewski2024`, the x variable of a featured law is mislabelled.
- On the overview tile this makes the paper's central result (mixture of experts beats dense models) appear reversed, while the tile shows its items as "verified".

**2. The site's headline claims about extrapolation are false for most curves.**
- The home page says "every curve shows where its data ends and extrapolation begins". The methodology page says a law "is drawn solid only inside the range of the data it was fitted on".
- In fact, 96 of the 147 drawn laws (65%) have no `fit_range` and are drawn solid over a display range. That includes laws whose source states the range (zheng2026rlcraftax, krajewski2024, porian2024, tian2025ling).

**3. Two cross-source tools mislabel or mix quantities.**
- The exponent atlas files many loss-decay exponents under "growth" panels.
- The compute-optimal comparator, at the start of this review, showed seven mixed-modal fits (four of them flagged implausible by A3) and dropped the Chinchilla replication its own caption refers to. Commit `6849486` partly fixed this; the README gallery figure is still the old one.

**4. The A3 "findings" are partly artefacts or not new.**
- The Table 3 vs 6ND check uses the reciprocal of the paper's stated ratio.
- The Approach 3 interval problem and the sensitivity to rounding are already in Besiroglu et al. 2024 and are visible in Hoffmann et al.'s Table 2. The paper's claim that the checks found inconsistencies "that the literature had not flagged" overclaims.

**5. Reproductions.**
- A1 is a computational reproduction: the same unweighted OLS run on METR's own per-model estimates.
- A2's main fit is inside Epoch's interval. The frontier variant, A2c, lies outside Epoch's published frontier interval, and that is not reported.

**6. Protocol deviations are not disclosed in the reports** (§12 below). The per-batch independent spot-check in protocol §5 was skipped before the batches were published as "verified". Under the protocol, the errors found here trigger a full re-check of the efficiency, modalities, test-time and RL batches.

**Error rate in the sample:**

| Sources in the sample | Count | Share | 95% Wilson CI | Extrapolated to the 135 sources |
|---|---|---|---|---|
| with at least one critical or major data/quote error | 5/34 | 14.7% | 6.4%–30.1% | about 9 to 41 sources |
| with at least one finding of any severity | 24/34 | 71% | 54%–83% | |

**Recommendation:** major revision. The fixes are mostly mechanical: relabel, add fit ranges, add a third line style, re-key the exponent panels, invert one ratio, attribute A3. The protocol's re-check of the affected batches is required before the "verified" claims stand.

**Counts:** 3 critical, 14 major, 30 minor.

---

## Critical

### C1. Krajewski et al.: N is total non-embedding parameters, not active parameters
**Where:** `data/sources/krajewski2024.yaml` laws[0] (`moe-granularity`): `x.label` ("Active parameters"), `setup.param_def: active`, and `setup.notes` ("the compute-optimal N refers to active parameters").

**What the source says:**
- The fit variables are "granularity G , total number of non-embedding parameters N , and number of training tokens D" (Sec. 5, before "129M to 3.7B").
- Sec. 6.1 gives "the following formula for the total number of parameters, N=d_model^2 * (8E+4) * n_blocks".
- The paper also contrasts "dense models α=-0.126 scales better with a total number of parameters than the MoE counterpart" (Sec. 5, after Table 1). With N on the x axis, MoE lying above dense at equal *total* parameters is what the paper says. Labelled as *active* parameters, the same curves contradict it.

**Numerical check against Table 2:**

| Configuration | Loss with N = total (active × (8·64+4)/12) | Loss with N = active | Table 2 |
|---|---|---|---|
| 64×1B, G=16 | 2.471 | 3.071 | 2.491 |
| 64×100M | 3.110 | 3.90 | 3.133 |

With N as total parameters, the law matches every Table 2 row to within 0.02.

**Effect on the site:**
- The overview tile "Fine-grained mixture of experts" overlays this curve on the dense fit (`krajewski2024/dense`) under the first law's x label, "Active parameters".
- The MoE curve lies above the dense curve at every x (N=1e8: 3.44 vs 3.11; N=1e10: 2.51 vs 2.40). That reverses the paper's conclusion, "the efficiency gap between dense and MoE models widens".

**Fix:**
- Set `x.label: Total non-embedding parameters (excluding router)`, `param_def: total`, and add a note that N is non-embedding.
- Add `x.fit_range: [1.29e8, 3.7e9]`, from "sizes ranging from 129M to 3.7B parameters" (Sec. 5).
- Rewrite `setup.notes`. On the tile, add a note that the curves compare models with equal total parameters, or convert x to active parameters (N_total = N_act·(8E+4)/12 at E=64).
- Then re-check the rest of the efficiency batch, as the protocol requires.

### C2. The claim that every curve marks extrapolation is false for 96 of 147 drawn laws
**Where:**
- `web/src/views/home.ts:53`: "every curve shows where its data ends and extrapolation begins".
- `web/src/views/pages.ts` (Methodology, "Fit ranges and extrapolation"): "A law is drawn solid only inside the range of the data it was fitted on".
- README line 3; `reports/literature-review.md` cross-cutting theme 2 ("The atlas draws this explicitly"); `reports/state-of-the-art-review.md` ("marks fitted ranges"); `reports/paper/paper.md` contribution 2.

**Problem:**
- `web/src/lib/lawModel.ts` `curveSegments` sets `inFit = true` whenever `x.fit_range` is null. `plotRange` then uses `plot_range` verbatim.
- 96 of the 147 laws that have a form and an x symbol have no `fit_range`, so they are drawn entirely solid, often over 4–5 decades.
- The per-chart summary text admits this ("drawn solid; treat its ends with caution"), but the headline claims do not.

**Ranges stated in sampled sources but not recorded:**

| Source | Stated range | Excerpt and locator |
|---|---|---|
| zheng2026rlcraftax | 1e15–1e17 | "the laws fit the data in [1e15,1e17] well" (Sec. 4.3) |
| krajewski2024 | 129M–3.7B | Sec. 5 |
| porian2024 | FLOP grid 1.25e16–2.56e19 | "FLOP grid of the form {1.25 x 10^16 * 2^i}, i=0..11" (Sec. 2.2) |
| tian2025ling | fitted up to 1e20, validated at 3e20 | "after fitting them on data up to 1e20 FLOPs" (Sec. 2.2) |

**Fix:**
- Never draw a curve solid without a `fit_range`. Use a third style (for example thin dotted gray, labelled "fitted range not stated").
- Audit all 96 laws for ranges the source states (the list is reproducible with `load_all()`, filtering `form and x.symbol and not x.fit_range`).
- Reword the five claims above.

### C3. The exponent atlas labels loss-decay exponents as growth exponents and mixes unlike quantities in one panel
**Where:** `web/src/tools/exponents.ts` (`DECAY_FORMS = {chinchilla, kaplan_nd, power_law, power_law_offset}`).

**Problem:** every exponent from another form is classed as "growth" and drawn under "How fast the optimum grows with <resource>", on an axis titled "Growth exponent a (y ∝ resource^a)". Panel grouping reproduced from `atlas.json`:
- **`growth|parameters`:** loss-decay exponents
  - krajewski2024 α
  - busbridge2025 α and α′
  - kaplan2020 `joint-ns` α_N
  - hilton2023 α_N (×4)
- **`growth|tokens`:** muennighoff2023 β, krajewski2024 β, busbridge2025 β and β′.
- **`growth|TB`:** yu2026weather b. The form `proportional_decay` is y ∝ x^−b.
- **`growth|steps`:** kaplan2020 α_S.
- **`growth|FLOPs`** mixes:
  - N_opt exponents, D_opt exponents and Tian's M_opt exponents;
  - hu2024minicpm's parameter-to-token *ratio* exponent (−0.10);
  - Jones's test-compute vs train-compute slope (−1.2).

**Protocol:** §6 A4 required panels "split by x variable (N, D, C) and by y metric, marked reducible vs total loss". The panels are keyed only by the unit string, and nothing is marked reducible or total.

**Fix:**
- Declare an `exponent_kind` and a sign convention for each exponent in `forms.yaml` (loss-decay, N-allocation, D-allocation, ratio, other).
- Key panels by (kind, x variable, y metric, `loss_kind`). Plot Kaplan-type exponents (no floor) separately from Chinchilla-type exponents (reducible term).

---

## Major

### M1. The compute-optimal comparator and its gallery figure
**Where:** `web/src/tools/computeOptimal.ts`; `docs/images/compute-optimal.png`; `reports/paper/figures/compute-optimal.svg`; the README gallery caption ("implied by each Chinchilla-form fit").

**Problem:**
1. At the start of this review, `.slice(0, 8)` over all Chinchilla-form laws in source order selected hoffmann2022 and all seven aghajanyan2023 modality fits.
   - Four of these A3 flags as implausible.
   - Image, speech and molecule tokens are not comparable with text tokens.
   - The selection dropped the besiroglu2024 replication that the tool's own caption refers to.
2. Commit `6849486` restricts the tool to pretraining-chapter fits, but the committed PNG and SVG still show the old selection.
3. Lines are still drawn solid from 1e18 to 1e27 FLOPs with no marking of where any fit's data ends.
   - sardana2023 `fit-all` gives 11.6 tokens/parameter at 1e18 and 0.6 at 1e27.
   - `fit-le100` gives 1638 at 1e18.
4. `.slice(0, 8)` still truncates silently.

**Fix:**
- Regenerate the figures (`uv run atlas figures`) and correct the caption.
- Dash each line outside the compute range implied by its fit ranges (about 6·N_min·D_min to 6·N_max·D_max).
- Remove the slice, or state the truncation.

### M2. Krajewski et al.: the dense fit is plotted far outside its data
**Where:** `data/sources/krajewski2024.yaml` laws[1] (`dense`): `x.plot_range [1e8, 1e10]`, `setup.param_def: unknown`, `other_inputs.D.fit_range [1.6e10, 1.3e11]`.

**What the source says:** "Table 4: Architecture and training variants (dense models). #parameters (nonemb) … 3M … 85M", trained on 16B to 66B tokens.

**Problem:** the plotted range starts more than one decade above the largest dense model, so the dense curve on the overview tile is pure extrapolation, drawn solid.

**Fix:** set `param_def: non-embedding`, `x.fit_range: [3e6, 8.5e7]` and `D.fit_range: [1.6e10, 6.6e10]`, and add a caveat to the tile.

### M3. Zheng et al.: the stated fit range is missing
**Where:** `data/sources/zheng2026rlcraftax.yaml` laws[0], laws[1] (the `&compute` anchor): `plot_range [1e15, 1e19]` and no `fit_range`.

**What the source says:** "the laws fit the data in [1e15,1e17] well and predict the Elo at 1e18 accurately" (Sec. 4.3).

**Problem:**
- Two decades of extrapolation are drawn solid on the overview tile "RL scaling laws in Craftax and Starpilot".
- The realized Elo at 1e19 (1312.3) is 80 points below the curve (1392.5).
- The tile also overlays Elo from two environments, each Elo relative to its own pool, on one axis.

**Fix:** add `fit_range: [1e15, 1e17]`, and add a tile note that Elo levels are not comparable across the two environments.

### M4. Wukong: "no fitted constants are published" is false
**Where:** `data/sources/zhang2024wukong.yaml` `caveats[0]`, `laws[0].setup.notes`, header comment.

**What the source says:**
- Sec. 7.2: "the relationship between quality and compute complexity (empirically, y=-100+99.56x^{0.00071} )".
- Also Sec. 7.2: "approximately translating to a 0.1% improvement for every quadrupling of complexity".
- Check: 99.56·(4^0.00071−1) ≈ 0.098%.

**Fix:**
- Delete the false clause.
- Record the fit, either as stats or under a form y = c + k·x^a with c = −100, k = 99.56, a = 0.00071.
- Add a stat `improvement_per_quadrupling_percent: 0.1`.
- Set y to "Relative LogLoss vs DLRM baseline (%)" (Sec. 7.1.2).

### M5. Kinetics: the sparse-attention gains are an oracle upper bound
**Where:** `data/sources/sadhukhan2025kinetics.yaml` `laws[0].stats.sparse_gain_low_cost_points`, `sparse_gain_high_cost_points`, and `explain.expert` ("gains over … points").

**What the source says:**
- "We use an oracle algorithm A= top- k here to present an upper bound of sparse attention" (Sec. 4.2).
- The practical method: "block sparse attention yields substantial gains-improving accuracy by 45 points in the low-cost regime … 8.58 x fewer resources" (Sec. 1).

**Fix:**
- Say "oracle top-k (upper bound)" in the stat notes and in the prose.
- Add the block top-k stats (45 points, 8.58×).
- State in `setup.metric` that best-of-N is oracle coverage.

### M6. Busbridge et al.: the truncated quote drops its condition
**Where:** `data/sources/busbridge2025.yaml` `quotes[0]`: "a teacher also requires training, supervised learning is generally preferable".

**What the source says:** the abstract first gives the positive result, "distillation outperforms supervised learning up to a compute level that scales predictably with student size". It then gives the quoted sentence with its condition: "Conversely, if only one student is to be distilled and a teacher also requires training, supervised learning is generally preferable".

**Problem:** the 15-word limit forced a cut that removes the condition, so the quote reads as a general claim against distillation.

**Fix:** use the 15-word quote "distillation outperforms supervised learning up to a compute level that scales predictably with student size", and keep the condition in `explain`.

### M7. "Verified" badges and claims overstate what is checked
**Where:**
- The tile, chapter and source badges ("N/N verified").
- `home.ts` stat tile ("quotes, constants and table values verified against the sources").
- README lines 3 and 36.
- `docs/adding-a-source.md` §0: "mistakes surface as errors rather than silently reaching the site".

**Problem:**
- Verification establishes only that a number token occurs somewhere in the document. It does not check symbol, sign, unit or axis.
- C1 reached the site with a full "verified" badge.
- Only the paper's limitations say this. The site's methodology page does not.

**Fix:**
- Rename the badge to "values found in source text".
- Add a methodology bullet saying that the meaning of each value (symbol, unit, axis, sign) is not machine-checked, and report this review's error rate there.

### M8. Constant matching is document-wide and weak for common decimals
**Where:** `src/atlas/verify.py` `verify_source`, and `textnorm.number_present`.

**Problem:**
- A constant passes as "found" if the value occurs anywhere in the whole text.
- The new "weak" context rule covers only whole numbers below 100. Common decimals (0.47, 0.1, 0.5) pass on any occurrence.
- `krajewski2024` c = 0.47 would pass even if Table 1 did not contain it.

**Fix:** match within the located region (the table, equation or section named by the locator, or a window around the first occurrence of the locator text), and require the symbol name to appear near the value for featured laws.

### M9. A3: the Table 3 vs 6ND check uses the reciprocal of the paper's ratio
**Where:** `src/atlas/derive.py` (`checks["chinchilla_table3_6nd_over_c"]` computes 6ND/C); `tests/test_consistency.py::test_chinchilla_table3_obeys_six_nd`, which asserts 0.99 ≤ 6ND/C ≤ 1.10; A3 Finding 2.

**What the source says:** Table A4 header "FLOP Ratio (Ours/ 6ND )", with values from 0.99 to 1.10 (App. F).

**Problem:**
- In the paper's direction, the 67B row gives C/6ND = 0.955, which is outside the stated range. The other rows give 0.991–1.000, inside it.
- So "Every row lies inside the 0.99–1.10 range" is wrong.
- The explanation "its token count looks rounded up" is speculative. The paper notes that 5.76e23 is Rae et al.'s value, against "6.3 x 10^{23}" from its own count (App. F). That is the likelier cause.

**Fix:** invert the ratio, update the test and the text, and give that explanation.

### M10. A3 "findings" that are already in the literature are presented as new
**Where:** README Highlights (A3 bullets 1 and 3); A3 report Findings 1 and 3; paper abstract and Conclusion ("inconsistencies inside published sources that the literature had not flagged").

**What the sources say:**
- Hoffmann et al. Table 2 prints "0.46 (0.454,0.455)" for Approach 3. The point estimate lies outside its own interval, with no need for the unrounded constants.
- Besiroglu et al. discuss the narrow interval (§3.2: "they report a confidence intervals of 0.454 to 0.455").
- They also discuss rounded vs unrounded constants and the tokens-per-parameter prescription (§3.1, §3.3).
- The A3 row "printed next to them: 0.454" is Besiroglu et al.'s transcription in their Table 1, not a Hoffmann value next to the constants.

**Fix:** attribute Findings 1 and 3 to Besiroglu et al., state that the printed point estimate is outside the printed interval, and drop "that the literature had not flagged".

### M11. A2: the frontier variant does not reproduce Epoch's frontier estimate, and this is not reported
**Where:** `reports/experiments/a2-epoch-reproduction/experiment.md` (Interpretation, "Frontier models grow faster … consistent with Epoch's finding").

**What the source says:** `sevilla2024compute` `laws[0].stats.frontier_x_per_year` is 5.3 (90% CI 4.9–5.7), defined as "Frontier models (running top ten by training compute), 2010 to May 2024" (Table A8).

**Problem:** A2c gives ×4.62 (4.39–4.83), outside that interval. The CSV's `Frontier model` flag is probably defined differently from Epoch's running top ten, and A2c runs to today rather than to May 2024.

**Fix:**
- Report A2c against 5.3 (4.9–5.7) as not reproduced.
- Add a variant computing the running top ten, cut at 2024-05-28.
- Label A2b and A2c as not pre-registered.

### M12. Protocol deviations are not disclosed
**Where:** `reports/preregistration.md` against what was done; `reports/planned-runs.md`; the A1 and A2 reports ("Method (fixed in advance)").

| # | Deviation |
|---|---|
| (a) | §5's independent 25% spot-check after each batch was not done before the six batches were merged and published as "verified". Under §5, the errors in this review trigger a full re-check of the efficiency (krajewski2024, busbridge2025, tian2025ling), modalities (zhang2024wukong), test-time (sadhukhan2025kinetics) and RL (zheng2026rlcraftax) batches. This 25% sample was also drawn across all sources, not within each batch. |
| (b) | A1: the "release vs. evaluation date" sensitivity was not run, and the 2019 start became "all-time". A1e (horizons over 16 h), A2b and A2c are post hoc but appear under "Method (fixed in advance)". |
| (c) | A4 (see C3). |
| (d) | R2, the candidate fact-check that would write `results/candidates_check.json`, was never run. Every row of `planned-runs.md` still reads "planned". |
| (e) | The order change (literature reviews written after curation) is disclosed only in `progress.md`. |
| (f) | The A3 examples named in the protocol (DeepSeek M_opt·D_opt = C; Jones's train/test trade-off) are not implemented. A DeepSeek-style M·D = C check would have surfaced the Tian convention issue (m8). |

**Fix:** add a "Deviations from protocol" section to the README, the paper and each experiment report. Run the batch re-checks.

### M13. The PRISMA-style flow is not auditable, and dropped items are not counted
**Where:** `reports/literature-review.md` (flow table); `reports/progress.md` ("values that could not be verified were left out of the entries").

**Problem:**
- 135 candidates, 135 included, 0 excluded and 0 added. No screening decisions, no search queries and no survey prompts are recorded, so the search cannot be reproduced.
- Items that failed verification were dropped without being counted. Protocol §7 says "Negative results (failed reproductions, dropped sources, failed quotes) are reported".

**Fix:** log the queries for each survey, the screening decisions, and every dropped quote or constant with its reason, and report the counts in the flow table.

### M14. Overview overlays compare absolute quantities that are not comparable
**Where:** `data/overview.yaml`:
- "One law, many modalities (Henighan et al.)": nats/token for images at three resolutions, video and math, where each modality has its own token;
- "RL scaling laws in Craftax and Starpilot": Elo relative to pools that differ by environment;
- "Speech language models" (cuervo2024): two tokenizations.

**Problem:**
- The build check compares only unit strings.
- The methodology page itself says "Losses are only comparable within the same dataset and tokenizer".
- Only the Aghajanyan tile carries a "compare slopes, not heights" note.

**Fix:** add such notes, or plot relative to x_ref, or split the tiles. Add a `comparable_with` tag that the build check enforces.

---

## Minor

### Source entries

| ID | Field | Problem | Source excerpt and locator | Fix |
|---|---|---|---|---|
| m1 | porian2024 laws[*].x (`&compute`), setup.metric | Display-only range, although the evaluation grid is stated. The Kaplan-reproduction rows use smoothed training loss. | "For FLOP values where validation loss is not available … we use the smoothed training loss" (Sec. 2.3) | Add `fit_range [1.25e16, 2.56e19]` and note the training loss in the setup of the kaplan-repro rows |
| m2 | anthropic2025claude37 laws[0].stats.max_thinking_tokens | A thinking-budget stat is attached to the SWE-bench law, which was run without extended thinking | 'Our main "no extended thinking" pass@1 result simply equips the model with the two tools' | Move it to a separate law, or delete it |
| m3 | anthropic2025extended laws[0].x.label, summary | "thinking tokens actually used". The text speaks of tokens "allowed" (not verified against the figure) | "according to how many thinking tokens it's allowed per problem" (caption) | Check the figure; use "allowed (budget)" if that is what the axis shows |
| m4 | brandfonbrener2024 explain.expert | Test-to-test is described as one model evaluated on two sets | "the test losses of two models trained on two separate train datasets (test-to-test)" (abstract) | Reword |
| m5 | busbridge2025 laws[0].fit_method; caveats[2] | Says "Least squares"; the paper fits a Huber loss. The caveat claims a cause the paper does not state. | "Huber_δ … with a Huber δ=10^{-4}" (App., Eq. 45/50); "We suspect this is due to our use of μP" | Use "Huber (δ=1e-4) on log-loss, L-BFGS-B, grid of initializations". Attribute only the lower E to μP, as a suspicion |
| m6 | caballero2022 caveats[0] | Says "close to the break"; the source requires points well past the break | "at least 720, and the break … happens at around training dataset size of 415" (Sec. 6) | Reword to "beyond the break" |
| m7 | choi2025debatevote laws[1].summary, explain.expert | Says "drifts down … as the martingale result predicts". A martingale predicts a flat trajectory. The two plotted series are those that decline most out of seven. | "the resulting trajectories are essentially flat" | Remove the attribution; plot all seven series or state why these two were chosen |
| m8 | tian2025ling laws[0–3]: params locators, x.plot_range, setup.notes; laws[5].stats.activation_ratio_percent | (i) The constants are in "Table 1", not Fig. 4. (ii) "range not stated" is wrong: fitted up to 1e20, validated at 3e20, while the plot runs to 1e23. (iii) M is defined per forward pass, but the constants give M_opt·D_opt = 0.999·C, whereas the appendix uses C_train ≈ 3·C_fwd. (iv) The trained model has 3.4%, not 3.1%. | "non-embedding FLOPs per token in a single forward pass" (Sec. 2.1); "C_train ~ 3 * C_fwd" (App.); "an activation ratio A of just 3.4%" (Sec. 5) | Fix the locators; add the fit range; add caveats for (iii) and (iv) |
| m9 | hu2024minicpm laws[0].stats.K_squared, caveats[0] | (Inference; uncertain) K²=0.01 with η=−0.10 gives D/N ≈ 4,000–11,000 over the study's compute in raw counts, but about 66–173 if N and D are in billions (Table 8 lists "N (B)"). The caveat blames only rounding. | "the data size should be 192 times larger than the model size on average" (Sec. 4.5) | Add the units caveat; set a derived fit range of about [1e17, 1.4e21] |
| m10 | ghorbani2021 laws[0].stats.largest_params_over; explain.layman | 3.0e9 is the total including 98M embedding parameters, shown on a non-embedding axis. "Quality" should be "loss". | "include 98 M parameters representing the softmax and embedding layers" (Table 3) | Note it or store 2.955e9; write "loss" |
| m11 | denain2026 caveats[0] | The hedge is dropped | "might partly be an artifact of measuring capabilities through benchmarks" | "possibly partly an artifact" |
| m12 | epoch2025gpt5 explain.layman | The authors' view is attributed to Epoch AI | "do not necessarily reflect the views of Epoch AI as a whole" | "Epoch AI researchers expect" |
| m13 | hernandez2021 laws[0].x.plot_range | The plot spans four decades; the source covers three. At the caption's example the law gives about 475×, against the caption's "approximately 1000x" (the constants match Table 1). | "3 orders of magnitude in fine-tuning dataset size" | Narrow the range; optionally note the difference |
| m14 | zheng2026rlcraftax laws[3].fit_method; caveats[0]; laws[2–3] | (i) The 1e14 exclusion applied to the hyperparameter laws, not to the FLOPs-per-frame fit. (ii) "cannot continue without bound" is not in the paper but cites `self`. (iii) The rounded constants differ from the Table 2 predictions by about 10%. | "using data between 1e15 and 1e17 FLOPs" (Sec. 4.2) | Correct the text; cite the atlas's own reasoning rather than `self`; add a rounding note |
| m15 | kwa2025metr caveats[0], caveats[1] | "markedly shorter" overstates the 2023–25 window. The messiness caveat omits that the trend is unchanged across messiness levels. | "this difference is still within margin of error" (App. F.1); "trends … are similar for the lower and higher messiness subsets" | Reword |
| m16 | jones2021 laws[0].stats.takeoff_compute_growth_per_board_size_x, random_to_perfect_elo_per_board_size | Not implied by the Table III constants, which give about 2.1× and 270 Elo per size; only the perfect-play 7× follows from them | "minimum training compute needed to see any improvement over random play increases by 4x" (IV-A) | Note that these are separate measurements, or add an A3 check |
| m17 | muennighoff2025s1 caveats[2] | The atlas's interpretation ("imitated rather than how it arises") cites `self` | traces "distilled from Gemini Thinking Experimental" (Sec. 1) | Keep the fact, mark the interpretation as the atlas's, or remove it |
| m18 | yu2026weather explain.layman | "more data rather than bigger models" reads as a bigger dataset; D is samples processed | "prioritize smaller models trained for longer durations" (Conclusion) | Reword |
| m19 | snell2024 explain.expert | "choosing between sequential revisions and verifier-guided search". The policy picks hyperparameters within one strategy. | "we did not experiment with PRM tree-search techniques in combination with revisions" (Sec. 8) | Reword |
| m20 | nguyen2026horizons laws[0].stats.task_families.locator; explain.expert | The locator says Sec. 2.2, but the value is in Sec. 2.4.2. "improve every … scoring rule" applies to point estimates against a shared-slope baseline. | "we split the 79 task families into 5 approximately equally sized folds" (Sec. 2.4.2); "the point estimates for our methods dominate the baseline on all metrics" (Sec. 2.5) | Fix the locator; qualify the claim |
| m21 | ord2025rlscale explain.layman; caveats[0] | "half as much per step of compute" should be "per tenfold increase". The caveat cites `openai2024o1` for the atlas's own tick inference. | "the slope of the RL-scaling trend is half as large" | Reword; mark the inference as the atlas's |
| m22 | zhai2024hstu caveats[0], explain.expert | "includes embedding parameters" is an inference, but cites `self`. 12.4% is the E-Task gain; the C-Task gain is 4.4% (Table 7). | (Table 7) | Mark it as an inference; write "up to 12.4%" |
| m23 | xai2025grok4 laws[0].setup.metric | Leaves out that tools were used | chart: "Text-only subset with Python and Internet tools" | Add it |

### Methodology, claims and site

| ID | File and field | Problem | Fix |
|---|---|---|---|
| m24 | reports/literature-review.md theme 4; reports/summary.md | "Vendor-reported results dominate test-time and agent scaling" contradicts the atlas's own flags: 8 of 23 test-time and 6 of 20 agent sources are vendor-reported (primary chapter) | Quantify, and use "a substantial minority" |
| m25 | reports/literature-review.md theme 1 | "Pure power laws are the exception": 68 of the 147 drawn laws (46%) use pure power-law forms (proportional, power_law_scale, power_law, proportional_decay, log10_linear, transfer_effective_data) | Reword, or count only fitted loss laws |
| m26 | README "Unlabelled axes" bullet | "a widely cited reading (100× per panel)" has no citation, and "implies" hides the assumption of standard base-ten minor ticks | Cite ord2025rlscale; write "implies, assuming standard decade minor ticks" |
| m27 | web/src/charts/lawTile.ts | Up to eight curves are told apart by color alone (same dash and width). Sliders and the extrapolation warning use only the first law's inputs. "Explain it" shows only the first source's explanation and caveat, so the Chinchilla tile shows no caveat from the replication. | Add direct end labels or vary dash and marker; add a warning for each law; add a caveat for each source |
| m28 | src/atlas/derive.py (`published = {4.1, [3.7, 4.6]}`, `chinchilla_c = 5.76e23`); web/src/tools/trends.ts (extrapolation to 2027.5) | Hand-typed copies of verified values, against "every number … generated from the data" | Read them from sevilla2024compute.yaml and hoffmann2022.yaml |
| m29 | README A1 and A2 verdicts; paper abstract ("Two pre-registered reproductions succeed"); progress.md ("depends strongly on the fit window"); A1 report ("markedly shorter") | (i) A1 re-runs METR's own unweighted OLS on METR's per-model estimates, so it is a computational reproduction. (ii) The criterion (point estimate inside a wide published interval) has little power. (iii) Window dependence was not tested: the windows are nested and the A1a and A1c intervals overlap (101.5–154.8 vs 96.2–116.3). | Use "computational reproduction"; test the slope difference with a paired bootstrap; hedge |
| m30 | tests/test_consistency.py tolerances | Windows such as 15–30 for "around 20" and 50–90 for "approximately 70" are the curator's choice, not "the source's rounding" (protocol §6 A3). The unrounded Hoffmann fit gives 59.1, not ≈70, which is not discussed. | Pre-specify tolerances from the printed precision; discuss the 59.1 vs 70 gap (budget or convention) |

---

## Sources checked and found correct

- **henighan2020:** all five L(N) fits in Table 1, the N_opt exponents, nats/token and PF-days; values at the range ends are plausible.
- **cottier2025prices:** 40×, 9×–900×, median 50×, the ≥4-points rule, BIC, the exclusions and the coverage caveat.
- **li2025misfitting:** the eight Table 1 counts. The atlas correctly follows Table 1 where the text differs.
- **lourie2025:** 46 tasks, 18 tasks, 39%; the quote is in context.
- **metr2026q4:** 3.61 [2.08–4.94], 110 and 105 days, 1.65 [0.79–3.99], about 3.2, 3.8 (correctly attributed to OpenAI) and 4.6 months.
- **rybkin2025:** the Eq. C.1 and C.2 values and signs, the Table 5 errors, and the median-fixing caveat.
- **sevilla2022eras:** Table 2 doubling times with CIs and medians, the n per era, B=1000 and the method description.
- **ord2025rlineff:** all ranges and the bits-per-token figures; the caveat.
- **xai2025grok4:** correct apart from the tool-use nit (m23).
- **hernandez2021:** correct apart from the plausibility note (m13).
- **No meaning errors found in the following checks:**
  - every constant and table value in porian2024, busbridge2025, choi2025debatevote, krajewski2024 (Table 1, Table 2), tian2025ling (Table 2 and the sign caveat on d), jones2021, muennighoff2025s1, kwa2025metr and zheng2026rlcraftax (where Eq. 4 reproduces Table 3 to within 1 Elo);
  - the sympy forms of these laws, against their equations.
