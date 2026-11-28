# Semantic re-check: `agents` and `macro` batches

**Date:** 2026-11-28. **Trigger:** review-1 findings m7 (choi2025debatevote), m12 (epoch2025gpt5) and m15 (kwa2025metr). Protocol §5 requires a full semantic re-check of every batch in which an error was found.

**Method:**
- Each YAML was read in full.
- Every constant, stat, form, range, quote, caveat and prose claim was compared with `uv run atlas grep` output from the pinned source version.
- Checks covered:
  - (a) meaning, sign and locator of each value;
  - (b) form against the equation, including units and which input is on x;
  - (c) a stated data range, recorded as `x.fit_range`;
  - (d) what each stat means: CI or range, units, model population;
  - (e) overclaiming, and the atlas's own inferences attributed to the source;
  - (f) quotes are fair and in context;
  - (g) `vendor_reported` on vendor posts.
- Severity uses review-1's scale:
  - **critical:** wrong data drawn on the site;
  - **major:** the meaning of a value or claim is wrong;
  - **minor:** wording, hedging or attribution.

**Totals:**
- 38 sources re-checked; 24 changed and 14 unchanged.
- 1 `fit_range` added.
- Errors fixed: 0 critical, 5 major and 36 minor. The 36 minor include review findings m7, m12 and m15, each counted once.

Only three laws in these batches have a drawable form:
- `kim2025agentsystems`: two laws.
- `sinha2025horizon`: one law. It is an analytic result, so it has no fitted range.
- `szot2026tooluse`: four laws. The tasks-per-app range across all 849 runs is not stated; the Sec. 4.2 sweep is 8 to 1024, but the S and D sweeps use other values of T.

Every other law has only stats or points, and the site does not draw a curve for these.

## agents batch

### anthropic2025multiagent: changed (1 minor)
- `caveats[1]`:
  - Old: "the multi-agent system spends far more tokens than the single agent".
  - New: the post does not give the token counts of the two compared systems; "several times" is inferred from the usage multiples and marked as an atlas inference.
  - Source: "agents typically use about 4x more tokens than chat interactions, and multi-agent systems use about 15x more tokens than chats" (Benefits section).

### kim2025agentsystems: changed (2 major, 1 minor; 1 fit range added)
- **Major.** `laws[0].x`:
  - Old: `plot_range [1, 9]`, with no fit range, and a note saying "The paper explores up to nine agents".
  - New: `fit_range [1, 4]`, `plot_range [1, 10]`. The note now gives the 1–4 agent counts and the paper's own extrapolation to 6 and 10 agents.
  - Source: "n_{a} : 1-4" (log-transform note, Table 4); "Extrapolation to larger teams via the fitted power law predicts ~69 turns at n=6" (Sec. 4.4).
- **Major.** `explain.expert`:
  - Old: "the best multi-agent variant ranged from 80.8% better to 70.0% worse".
  - New: the range is of multi-agent performance relative to a single agent. +80.8% is centralized coordination on financial reasoning; −70.0% is independent agents on sequential planning. −70% is the worst PlanCraft variant, not the best.
  - Source: "{+}80.8% relative improvement (structured financial reasoning under centralized coordination) to {-}70.0% degradation (sequential planning under independent coordination)" (Sec. 1).
- **Minor.** `stats.baseline_x_agents_coef_magnitude.note`: added that under cluster-robust standard errors this term is reported only as a directional pattern.
  - Source: "baseline_x_agents ) show standard error inflation up to 2.9x … we report these as directional patterns" (App., robustness).

### qian2024macnet: no change
Eq. 6, the topology-specific constants, and the Table 1 values (0.6522, 0.6078, 0.5757) were checked. So were 0.9% (compute-matched majority voting) and 3.67% (profile ablation).

### li2024moreagents: changed (2 minor)
- `explain.expert`:
  - Old: "so sampling-and-voting is a substitute for model scale that saturates as the base accuracy approaches the task ceiling".
  - New: cites Table 2's cases where a smaller model with the ensemble beats a larger model queried once. The saturation reading is marked as an atlas inference.
  - Source: "The bolded instances indicate that smaller LLMs outperform the larger LLMs" (Table 2 caption).
- `caveats[1]`: added that the paper acknowledges the cost.
  - Source: "such a challenge of escalating costs commonly exists in works requiring multiple LLM calls" (Limitations).

### du2023debate: changed (2 minor)
- `explain.expert`:
  - Old: "Scaling agents and rounds is reported as monotone in Figure 10".
  - New: on arithmetic, accuracy rises with more agents and more rounds; rounds beyond four perform about the same as four.
  - Source: "additional debate rounds above four led to a similar final performance to 4 rounds of debate" (Sec. 3.1).
- `laws[0].setup.notes`:
  - Old: "All experiments use gpt-3.5-turbo-0301".
  - New: adds "(Figure 11 also mixes in other models)".
  - Source: "We use chatGPT-based language model in all our experiments except those in Figure 11" (Sec. 3.1).

### choi2025debatevote: changed (review m7)
- `laws[1].summary`:
  - Old: "stays roughly flat or drifts down … as the martingale result predicts".
  - New: the authors call the trajectories essentially flat, consistent with a martingale. The atlas reads Table 6 as mostly little change, with Formal Logic and GSM8K declining early. This reading is marked as the atlas's.
  - Source: "the resulting trajectories are essentially flat, which is consistent with the theoretical property that the expected value of a martingale remains unchanged" (Sec. 4).
- `laws[1].points`:
  - Old: 2 of the 7 Table 6 series (GSM8K and Formal Logic, the two that decline most).
  - New: all 7 Qwen2.5-7B series, 35 points.
  - `eval_set` and `notes` now list all seven benchmarks and say the Llama block is not plotted.
  - Source: "Table 6: Raw mean accuracy values for Figure 4. Top row is from Qwen2.5-7B-Instruct" (App. E).
- `explain.expert`:
  - Old: "the per-round agent means in Table 6 are flat to declining".
  - New: the authors call the means essentially flat. In the atlas's reading, only the Llama model on Arithmetics rises noticeably, and Formal Logic declines for both models.
  - Source: Table 6, Llama Arithmetics 0.6340 → 0.7280.

### kimi2026k25: changed (1 minor)
- `explain.expert`:
  - Old: "using rewards for spawning and finishing sub-agents".
  - New: adds that these are auxiliary terms, annealed to zero during training and added to the task-outcome reward.
  - Source: "r_PARL = λ1·r_parallel + λ2·r_finish + r_perf … The hyperparameters λ1 and λ2 are annealed to zero" (2. Agent Swarm).

### kimi2026k25report: changed (1 major)
- `laws[0]`: added stat `browsecomp_single_discard_all_percent` = 74.9 (Table 4).
- `summary`, `caveats[0]` and `explain.expert` now say that the swarm's comparison point is the single agent without context management. With Discard-all context management, the single agent comes much closer on BrowseComp.
- Source: "K2.5 achieves 60.6% without context management techniques, 74.9% with Discard-all context management" (Sec. 5.1.2).

### kimi2026k26: no change
300 sub-agents and 4,000 steps (versus 100 and 1,500 for K2.5), and 5 autonomous days, all match the page. `vendor_reported` is set.

### anthropic2025claude4: changed (1 minor)
- `laws[0].setup.notes`:
  - Old: "Single-attempt scores are without extended thinking".
  - New: "pass@1 averaged over ten trials, without test-time compute".
  - Source: "72.5% and 72.7% pass@1 with bash/editor tools (averaged over 10 trials, single-attempt patches, no test-time compute" (footnote 1).

### ehrlich2025codemonkeys: changed (2 minor)
- `caveats[1]`:
  - Old: "shows that selection, not generation, limits the final result".
  - New: selection closes about half of the gap between random selection and coverage (less for the ensemble), and the paper says better selection alone could raise scores.
  - Source: "Our approach to selection recovers roughly half of the score gap between random and oracle selection" (Sec. 3).
- `explain.expert`:
  - Old: "give similar coverage".
  - New: "often give similar coverage".
  - Source: "different ways of allocating an inference budget … often lead to similar coverage values" (Sec. 1).

### zhu2025agentttc: no change
The Table 1, 2 and 5 values, the 165 tasks, and the pass@k definition were checked.

### shen2025tti: changed (2 minor)
- `laws[0].summary`:
  - Old: "more than spending similar extra compute on longer per-step thinking or best-of-n".
  - New: each method was applied once (Table 6); Figure 2 makes the token-budget comparison.
  - Source: "Results averaged over 3 runs on WebArena subset. All methods are applied once." (Table 6).
- `caveats[0]`:
  - Old: "effect sizes of a few points are close to run-to-run variation".
  - New: results are averaged over three runs with no reported variance, and the noise reading is marked as an atlas inference.

### sinha2025horizon: changed (1 minor)
- `explain.expert`:
  - Old: "GPT-5 thinking … versus 432 for the next best model".
  - New: "GPT-5 … versus 432 for Claude Sonnet 4, the next model the paper lists".
  - Source: "GPT-5 (codenamed Horizon) with 2176 steps and others like Claude-4 Sonnet (432 steps)" (Result 7).

### yang2026diversity: changed (1 major, 1 minor)
- **Major.** `laws[1]`:
  - Old: summary "Averaged over seven benchmarks"; `setup.metric` "accuracy averaged over seven benchmarks".
  - New: the Table 2 caption does not state how the benchmarks are aggregated, and its values differ from the Table 1 averages: L1 Vote at 16 agents is 65.34, while the Table 1 Average Homog Vote is 73.6. The summary now says "matched or exceeded", following the abstract.
  - Source: "Table 2: Efficiency gains from diversity. Number of agents needed to match L1 (N=16) baseline." (Table 2).
- **Minor.** `caveats[0]`:
  - Old: "single runs are reported without uncertainty".
  - New: "results are reported without uncertainty". L1 and L2 are averages over three single-model runs.
  - Source: "Results are averaged over the three single-model runs" (Sec. 5.1).

### li2026mas: changed (1 major, 3 minor)
- **Major.** `laws[1]`:
  - Old: stat `drop_percent`; summary "fell by 27.45%".
  - New: stat `drop_points`; summary "fell by 27.45 percentage points". This is an absolute drop, matching Abstract Algebra (52.94% to 25.49%).
  - Source: "Abstract algebra showed a similar overall decline from 52.94% to 25.49%" (App. D).
- `laws[0].setup.notes`: added that Philosophy under AutoGen declines monotonically.
  - Source: "Philosophy declines monotonically from 94.12% (n=2) to 86.67% (n=8)" (Sec. 4.4).
- `explain.expert`:
  - Old: "which rules out context length alone as the cause".
  - New: "which the paper takes as evidence that context length alone does not explain the decline".
- `explain.layman`: "do better" → "can do better".

### szot2026tooluse: changed (1 minor)
- `caveats[1]`: the advice not to interpolate between per-size fits is now marked as an atlas inference.
- Form, Table 3 constants, the X = A·S·D slider default (64·4·4) and the FLOP convention were all checked against Eq. 4.2 and App. C.

### li2026subagents: no change
1.41–3.31x tokens, 14.3 and 24.0 points, the McNemar/Holm result, 354 tasks and 2,124 executions were checked.

### yuan2026subagents: changed (2 minor)
- `laws[1].summary`:
  - Old: "is close to the cap at which the score peaks".
  - New: the link is the paper's hypothesis: 2.82 bridge edges suggest three to four subtasks.
  - Source: "We hypothesize that this can be plausibly attributed to the task structure itself … approximately 2.82" (Sec. 5.4).
- `caveats[0]`:
  - Old: "Each configuration is a single run".
  - New: no uncertainty is reported, and repeated runs are stated only for Terminal Bench.
  - Source: "each task is attempted three times … averaged over the three runs" (Terminal Bench, Sec. 5.1).

### novikov2025alphaevolve: no change
0.7%, 23%, 1%, 48 multiplications and 56 years were checked. `vendor_reported` is set.

## macro batch

### kwa2025metr: changed (review m15, plus 1 minor)
- `caveats[0]`: added that improvement over time is similar for the lower- and higher-messiness subsets, with no plateau specific to messier tasks.
  - Source: "trends in AI agent performance over time are similar for the lower and higher messiness subsets" (App. F.2).
- `caveats[1]`:
  - Old: "markedly shorter doubling times".
  - New: "shorter", plus the paper's statement that the gap between the 2023–2025 and 2019–2025 trends is within margin of error.
  - Source: "However, this difference is still within margin of error." (App. F.1).
- `explain.expert`: the same hedge is added to the 172-day figure, and the 70-day figure is attributed to SWE-bench annotator time estimates.

### metr2026th11: changed (2 minor)
- `caveats[1]`: the "not independent" conclusion is marked as an atlas inference, with the reason (same original tasks).
- `caveats[2]`:
  - Old: "a single rate summarises the record poorly; later updates report still shorter doubling times on harder tasks".
  - New: the first clause is marked as an atlas inference. The second now reads "a later update reports a still shorter doubling time on a harder, automatically scored task subset".

### metr2026q4: changed (1 minor)
- `laws[0].setup.notes`:
  - Old: "TH2 tasks are harder at a given length, so horizons on the combined suite are lower than on TH1.1 alone".
  - New: METR describes TH2 as "generally a harder set of tasks at a fixed time horizon". The "so horizons are lower" inference is removed. Added that the TH2 (verifiable) trend excludes GPT-4o and o1.
  - Source: "since GPT-4o and o1 fail all TH2 verifiable score thresholds" (footnote 52).

### epoch2026trends: no change
All 11 rates, their 90% CIs and their start years match the page.

### sevilla2024compute: no change
The Table A8 values, the CI levels (including the 80% labels) and the "tentative" wording were checked.

### sevilla2022eras: no change
Already confirmed in review-1.

### ho2024algorithmic: no change
8.4 [4.5, 14.3], 7.8, 8.6, 8.8 [−30.6, 34.8], 7.2x at 1e25 FLOP, 4.6% of reducible loss and C ≈ 6ND were checked.

### sevilla2024scaling2030: changed (1 minor)
- `stats.chips_median_flop`:
  - Old: `ci [1e29, 5e30]`, labelled in the note as a range.
  - New: no `ci`. Two new stats, `chips_low_flop` (1e29) and `chips_high_flop` (5e30), are explicitly a range of estimates, not a CI.
  - `explain.expert` now shows the range.
  - Source: "our estimates ranging from 20 million to 400 million H100 equivalents, corresponding to 1e29 to 5e30 FLOP" (Summary).

### epoch2026eci: no change

### cottier2025prices: no change
Confirmed in review-1.

### emberson2026price: no change

### hobbhahn2023hardware: changed (1 minor)
- `stats.tensor_fp16_speedup_x.note`: added the report's hedge.
  - Source: "we estimate, though using limited amounts of data, that using tensor-FP16…" (Summary).

### xiao2024densing: no change
The 0.0073 slope, 95 days, R² 0.912, 88 days, 266.7x and 2.6 months were checked.

### epoch2026models: no change
Frontier means top 5 here, unlike the top 10 in sevilla2024compute; both are correct for their sources.

### owid2025scaling: changed (1 minor)
- `caveats[1]`:
  - Old: "the page is maintained and revised over time".
  - New: "OWID says it will update the key metrics monthly".
  - Source: "we will update key metrics … on a monthly basis" (closing section).

### aiindex2026: changed (2 minor)
- `laws[0].summary`:
  - Old: "Figures from the first top takeaway".
  - New: "the first and the fourth". The OSWorld figures come from takeaway 4.
- `caveats[1]`: now cites `self` as well as `epoch2026models`. The claim was verified in the report PDF.
  - Source: "Using Epoch AI's curated dataset of notable models, this section examines…" (PDF, Sec. 1.1).

### epoch2025gpt5: changed (review m12, plus 2 minor)
- `explain.layman`:
  - Old: "Epoch AI expects".
  - New: "The authors, Epoch AI researchers writing in a personal capacity, expect". It also opens with "The authors argue".
  - Source: "These posts solely represent the views of the authors, and do not necessarily reflect the views of Epoch AI as a whole." (header).
- `laws[0].summary` and `setup.notes`: changed from "Epoch AI's estimates" to the authors' estimates.
- `stats.pretraining_reduction_x.note`: added footnote 3's hedge.
  - Source: "should be taken as a rough estimate to illustrate the magnitude of the savings" (footnote 3).
- `stats.gpt45_pretraining_cost_usd.note`: added that the figure is illustrative, citing footnote 4.
- `caveats[1]`: "need not hold for larger models" is now marked as an atlas inference.

### metr2026timehorizons (seed): changed (2 minor)
- `explain.expert`: the 187.778-day figure is now marked as stitched: pre-2023 models use their original-suite estimates.
  - Source: data file key `all_time_stitched`.
- `setup.notes`: "confidence intervals" → "95% confidence intervals".
  - Source: page tooltip "95% CI".

## Remaining doubts
- **sinha2025horizon `horizon-length`:** this is an analytic law, true for any p in (0, 1). Without a `fit_range`, the site will draw it in the "range not stated" style, which suits a fitted law, not a derivation. The schema has no way to mark a law as analytic.
- **kim2025agentsystems `message-density`:** the range of c in the fit is not stated. The architecture means are 0.24 to 0.41, but individual configurations may extend beyond them. It stays display-only.
- **szot2026tooluse:** the tasks-per-app range across all 849 runs is not stated, so no `fit_range` was set.
- **yang2026diversity Table 2:** what the Table 2 numbers aggregate (benchmarks, base models, runs) is unclear, so they are not comparable with the Table 1 average row.
- **xiao2024densing:** the paper's 88-day figure matches ln 2 combined with the 3.3-month (Highlights) rate, not the 95-day body rate. It is recorded as stated.

## Verification

`uv run atlas build` passes. The last line of `uv run atlas verify --source <the 24 changed ids> --no-save` is:

```
verification (not saved): 0 failing items, 0 metadata problems
```
