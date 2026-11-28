# Audit 2, batch `rl`: re-check report

**Date:** 2026-11-28 · **Auditor:** Claude Code (re-check agent), following [protocol.md](protocol.md) and [agent-brief.md](agent-brief.md). No other file in `reports/reviews/` was read.

## What was checked and how
All 15 sources in the batch were checked in full: cheng2026isocompute, deepseek2025r1, deepseek2025v32, denain2026, elkishky2025, hilton2023, khatri2025scalerl, kimi2025k15, liu2025prorl, rybkin2025, tan2025rlpost, xai2025grok4, you2025reasoning, yue2025rlvr, zheng2026rlcraftax.

For each source I compared every field with the cached source text, using the brief's `srcgrep.py` helper (arXiv HTML at the pinned version, or the cached page for blogs). The fields were metadata (checked with `--meta`), every constant and statistic, the form and its parameterisation, axes and fit ranges, setup, points, quotes (verbatim text and license limits), all prose, and the source's `data/candidates.csv` row. Specific checks:
- **Sigmoid form.** The ScaleRL form (`sigmoid_saturating`) matches Eq. 1 term by term: R0 is the starting reward, A the asymptote, C_mid the midpoint compute and B the slope. All 10 rows of Table 1 match the file.
- **Hilton constants.** For all four Hilton laws, β and N_c·E_c were recomputed from α_N and α_E with Lemma 1, and the optimal-size exponents from 1/(1+α_N/α_E). All agree with the file to the printed precision.
- **Zheng laws.** The Elo law and the FPF law were evaluated at 1e18 and 1e19 FLOPs. They reproduce Table 3, and Table 2 approximately, as the file already notes.
- **ProRL gains.** The evaluation-section gains were recomputed from Tables 1–3 (15.69, 14.41, 25.92, 21.97, 54.82). This confirms the file's inference that they are absolute differences in percentage points.
- **DeepSeek-R1 v1.** The cached v1 text was compared with v2 to check the caveat about the earlier version (v1 printed 71.0).
- **Validation.** `load_selected` passes on all 15 files. `atlas verify --source … --no-save` passes with 0 failing items for every edited source.

## Findings by severity
| Severity | Count |
|---|---|
| critical | 0 |
| major | 0 |
| minor | 20 |
| nit | 2 |

18 are fixed in the batch's own files. 4 are `needs-decision` because they concern `data/candidates.csv`.

## Findings (one line each)
- rl-01 (minor, fixed): khatri2025scalerl `A_error_margin` was located at App. A.7, but the value is in App. A.5 and Fig. 8a. It also comes from three runs of the reference recipe (batch 768), not from the long run it sits under. Locator and note corrected.
- rl-02 (minor, fixed): khatri2025scalerl `compute_unit` now names the GPU (Nvidia GB200).
- rl-03 (minor, fixed): khatri2025scalerl setup notes said every fit ends at half the target budget. This contradicted the recorded Scout fit range (fit to 16k GPU-hours of a 50k run), so the exception is now stated.
- rl-04 (minor, fixed): tan2025rlpost had no FLOP convention. Added: 6NT per training step with non-embedding N, and no separate term for rollouts. Noted that the paper does not say which N enters Eq. 2.
- rl-05 (minor, fixed): tan2025rlpost `eval_set` now says 500 in-domain held-out problems drawn from the training distribution.
- rl-06 (minor, fixed): tan2025rlpost had an unrecorded internal inconsistency. Table 4's held-out pass@1 is higher than one minus Table 5's loss at all 14 Qwen size/variant pairs. Added as a note and as a caveat citing self.
- rl-07 (minor, fixed): yue2025rlvr layman text was unscoped ("at least as many problems") and stated the authors' interpretation as fact. It is now scoped and attributed.
- rl-08 (minor, fixed): yue2025rlvr caveat said ProRL's base model "fails at any sampling budget". Changed to "every sampling budget it tested", since ProRL used at most 256 samples.
- rl-09 (minor, fixed): liu2025prorl layman said "never solve, no matter how many tries". Now hedged to the budgets tested.
- rl-10 (minor, fixed): liu2025prorl dispute note said "never solves". Now hedged to the sampling budgets tested.
- rl-11 (minor, fixed): liu2025prorl caveat presented confounded gains as the paper's statement. Now labelled as atlas inference.
- rl-12 (minor, fixed): deepseek2025r1 caveat said v1 came "from a shorter run", but v1 states no step count. Reworded.
- rl-13 (minor, fixed): deepseek2025r1 layman said "DeepSeek showed … only a reward for correct answers". Now "reports", and the format reward is mentioned.
- rl-14 (nit, fixed): deepseek2025r1 self-consistency value now notes Cons@16.
- rl-15 (minor, fixed): xai2025grok4 caveat cited ord2025logx as if Ord had commented on the Grok chart. It now says Ord made the general point about earlier charts.
- rl-16 (minor, fixed): xai2025grok4 expert text said the post "supports" the pretraining-scale claim. Now "documents the developer's own claim".
- rl-17 (minor, fixed): rybkin2025 Table 5 error was called "relative" and had no domain. The paper does not define the error measure. Added the OpenAI Gym domain (from Sec. 4.4).
- rl-18 (minor, fixed): elkishky2025 layman stated a vendor result from simulated contests as fact. Now attributed.
- rl-19 (minor, needs-decision): candidates.csv deepseek2025r1 note uses the v1 value 71.0. Proposed: 77.9 (v2), with v1 noted.
- rl-20 (minor, needs-decision): candidates.csv tan2025rlpost org is "unknown". Proposed: Shanghai AI Laboratory.
- rl-21 (minor, needs-decision): candidates.csv cheng2026isocompute has org "unknown" and claim_strength "law", but the YAML says "trend". Proposed: set the org and use "trend".
- rl-22 (nit, needs-decision): candidates.csv zheng2026rlcraftax first author is "Zheng". Proposed: "Zeyu Zheng".

## Could not check, and why
- **Figure-only content.** I did not digitise figures: the ScaleRL fit windows of runs other than bs2048 and Scout, the Grok 4 chart axis, Kimi's iteration curves and the IsoCompute fitted constants. The files already say these are figure-only and record no values for them.
- **Rybkin σ\* law.** App. C prints an identical σ\* law (1.4e8 · F0^-0.53) for both DMC and OpenAI Gym, which may be a copy error in the paper. The file uses only the DMC value. A copy error cannot be shown from the text, so no change was made.
- **Hilton parameter range.** Hilton's fitted parameter range is computed from Sec. 3.1 and App. D rather than stated outright. The file discloses this, and also the source's own inconsistency about the largest model.
- **Zheng hyperparameter laws.** The Zheng batch-size and learning-rate laws are omitted from the file. That is a coverage choice, not an error.
- **Verdict freshness.** The edits to rl-01's locator and note may change that item's content hash. A saved `atlas verify` run by the lead auditor is needed for verdict freshness. The run without saving passes.

## Sources checked and found correct (no finding)
cheng2026isocompute (YAML; only its candidates row has a finding), deepseek2025v32, denain2026, hilton2023, kimi2025k15, you2025reasoning, zheng2026rlcraftax (YAML; only its candidates row has a nit). In these files every constant, quote, date, license and prose claim matches the source.
