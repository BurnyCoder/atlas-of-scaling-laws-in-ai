# Audit 2, batch `testtime`

**Auditor:** Claude Code (re-check agent) · **Date:** 2026-11-28 · **Protocol:** [protocol.md](protocol.md), [agent-brief.md](agent-brief.md). Findings: [findings-testtime.json](findings-testtime.json).

## Sources checked (all 23) and how
agarwal2025tts, anthropic2025claude37, anthropic2025extended, anthropic2025opus45, arc2024o3, brown2024monkeys, chen2024calls, gemini2025report, google2025flash, jones2021, li2022alphacode, li2026tail, muennighoff2025s1, openai2024o1, openai2025gpt5, openai2025o3, roberts2026t2, sadhukhan2025kinetics, schaeffer2025monkeys, setlur2025, singhi2025, snell2024, wu2024inference.

- **Text.** Every constant, stat, point, quote, locator and prose claim was searched in the cached normalized text with the brief's `srcgrep.py` helper; arXiv metadata (title, authors, v1 date, latest version, license) was compared with `--meta`.
- **Figures.** Where a claim rests on a figure, the figure itself was viewed in the built-in browser:
  - openai2024o1 `compute.png`: digitized points and the minor-tick calibration are plausible.
  - jones2021 `train_test.svg`, rendered: the printed equation `log10(test) = -1.2·log10(train) + 0.004·elo + 29` and the Elo contours from -1500 to -250 match.
  - anthropic2025extended AIME and GPQA charts: point labels 2,183 and 22,490 tokens, the axis titles and the scoring-model versus majority-vote curves match.
  - google2025flash chart: budgets 0K to 24K, GPQA diamond monotone, LiveCodeBench v5 flat between 16K and 24K.
  - openai2025o3 `o3-o4_AIME2025.png`: the expert and layman statements about o3 versus o1 match.
  - li2026tail Fig. 2(d) and 2(e) SVG panels.
- **Embedded chart data.** The Vega-Lite data in the cached OpenAI pages was read for openai2025gpt5 and openai2025o3.
- **Arithmetic.**
  - jones2021: the derived quantities from Table III were recomputed (430/510 decades per board size gives about 7x; 160/510 gives about 2.1x, not the stated 4x).
  - arc2024o3: the $80/M repricing reproduces three of the four cost rows.
  - schaeffer2025monkeys: natural-log constants are consistent with Brown et al.'s pass@1 and pass@10k.
  - wu2024inference: the regression is consistent with the budgets in Fig. 1.
- **Candidate rows.** Every `data/candidates.csv` row was compared with its YAML.
- **Validation.** `load_selected` passes for all edited files.

## Findings by severity
| Severity | Count | Fixed | Needs decision |
|---|---|---|---|
| critical | 0 | 0 | 0 |
| major | 2 | 2 | 0 |
| minor | 13 | 9 | 4 |
| nit | 5 | 3 | 2 |

Sources with a critical or major finding in their data file: **li2026tail, openai2025gpt5** (2 of 23).

## Findings, one line each
| ID | Source | Sev. | Finding | Status |
|---|---|---|---|---|
| 01 | li2026tail | major | The example (best-of-N 337.9 at N=1000, SLG 338.1 at N=500) is attributed to AIME 2024 in the text. Fig. 2 shows these values on AMC 2023, and the same section gives AIME 2024 (7B) as 256.0 vs 247.1. Benchmark relabelled as uncertain, caveat (self) added. | fixed |
| 02 | li2026tail | nit | param_def `total` was a guess, changed to `unknown`. | fixed |
| 03 | openai2025gpt5 | major | The caveat said the token savings cannot be tied to benchmarks or a curve. The post's charts give pass@1 against average output tokens at three effort levels on CharXiv-Reasoning, SWE-bench Verified and GPQA Diamond. Caveat, eval_set and notes corrected. | fixed |
| 04 | openai2025gpt5 | minor | Those chart values are not recorded as points. Proposed: add them. | needs-decision |
| 05 | schaeffer2025monkeys | minor | fit_range [1, 10000] was inferred from the sample count, not stated; changed to plot_range. | fixed |
| 06 | schaeffer2025monkeys | minor | The fit_method locator was Sec. 3; the least-squares statement is in Appendix C. | fixed |
| 07 | singhi2025 | minor | fit_range [3, 32896] was computed by the atlas, not stated; changed to plot_range. | fixed |
| 08 | singhi2025 | minor | The caveat said the appendix gives no exponents for other models; it gives different ones (0.75/0.32, 0.69/0.43). | fixed |
| 09 | singhi2025 | minor | sc-vs-genrm eval_set omitted AIME 2025 (QwQ-32B) and LiveCodeBench. | fixed |
| 10 | wu2024inference | minor | param_def `total` for the N axis is not stated by the paper; changed to `unknown`, with a note. | fixed |
| 11 | brown2024monkeys | minor | "Best" selection method should be the method with the largest gain (40.50% to 41.41%). Summary, expert and stat notes reworded. | fixed |
| 12 | anthropic2025opus45 | minor | The layman text said "at lower cost"; the post states only fewer tokens. | fixed |
| 13 | sadhukhan2025kinetics | minor | The source gives both "over 60" and "over 50" points for oracle sparse attention; the inconsistency is now noted. | fixed |
| 14 | agarwal2025tts | nit | The setup note contradicted the file's own caveat on the parameter range. | fixed |
| 15 | openai2024o1 | nit | The test-time panel lacked an eval_set. | fixed |
| 16 | li2026tail (csv) | minor | candidates.csv org is `unknown`; should be University of Toronto / University of Hong Kong. | needs-decision |
| 17 | gemini2025report (csv) | minor | candidates.csv title and first author differ from arXiv. | needs-decision |
| 18 | singhi2025 (csv) | minor | candidates.csv title differs from arXiv ("When To Solve, When To Verify"). | needs-decision |
| 19 | arc2024o3 (csv) | nit | candidates.csv first_author is `ARC Prize`; the page gives François Chollet. | needs-decision |
| 20 | google2025flash (csv) | nit | candidates.csv first_author is `Google`; the page gives Tulsee Doshi. | needs-decision |

Not filed as findings:
- **Proposed tier and claim strength.** candidates.csv differs from the YAML for snell2024, chen2024calls, anthropic2025extended, google2025flash, openai2025o3, li2022alphacode, schaeffer2025monkeys, singhi2025, muennighoff2025s1 and sadhukhan2025kinetics. The preregistration describes these columns as proposals, so the differences are expected.
- **param_def `total` on laws without a parameter input.** This affects muennighoff2025s1, li2022alphacode, singhi2025, agarwal2025tts and sadhukhan2025kinetics. It is harmless, so it was left unchanged.

## What could not be checked
- **Proprietary figure values.** Anthropic, Google and OpenAI chart values that are not printed were checked visually only (shape, labels and ordering), not numerically.
- **Gemini 2.5 report Figure 4.** It was not viewed. The entry records no values from it, and its benchmarks match the caption.
- **Opus 4.5 effort chart.** The candidates note mentions one, but it is not among the page's current images, so it could not be inspected.
- **Pinned versions only.** Each arXiv source was checked against its pinned version; earlier or later versions were not compared.

## Sources checked and found correct (no finding in the data file)
anthropic2025claude37, anthropic2025extended, arc2024o3, chen2024calls, gemini2025report, google2025flash, jones2021, li2022alphacode, muennighoff2025s1, openai2025o3, roberts2026t2, setlur2025, snell2024.

jones2021 already records, as an atlas check and a caveat, that two of the paper's derived quantities do not follow from Table III. arc2024o3 already records the un-repriced public high-efficiency row. Both observations were confirmed.
