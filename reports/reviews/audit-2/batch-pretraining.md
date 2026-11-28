# Audit 2, batch `pretraining`: re-check report

**Date:** 2026-11-28 · **Agent:** re-check agent, batch `pretraining` (Claude Code) · **Protocol:** [protocol.md](protocol.md), [agent-brief.md](agent-brief.md) · **Findings:** [findings-pretraining.json](findings-pretraining.json)

## Scope and method
I checked all 19 assigned sources: besiroglu2024, bhagia2024, brandfonbrener2024, choshen2024, deepseek2024llm, gadre2024, hestness2017, hoffmann2022, hu2024minicpm, kaplan2020, li2025farseer, llama3-2024, openai2023gpt4, pearce2024, porian2024, ruan2024, sardana2023, shukor2025, ye2024mixing.

For each source I did the following:
- **Metadata.** I compared title, full author list, v1 date, pinned version and license with the cached arXiv metadata, using a script. All match. The only differences are the three that the YAML comments already explain: the stray ":" author of DeepSeek, two Llama 3 names that arXiv splits in two, and OpenAI as a single author.
- **Values.** I read every constant, stat, point and quote in the normalized cached text with the brief's `srcgrep.py` helper. I checked both the value and its meaning: symbol, row and column, axis, units, total vs non-embedding parameters, reducible vs total loss, and nats vs bits.
- **Forms.** I checked each law's functional form against `data/forms.yaml` and `data/forms.d/pretraining.yaml`.
- **Prose and rows.** I read the prose, caveats and disputes, and this batch's rows in `data/candidates.csv`.
- **Arithmetic.** I recomputed every "atlas arithmetic" claim, including:
  - the Chinchilla frontier at the Gopher budget: about 93 tokens per parameter with the printed constants against about 59 with the unrounded ones, so the claim "differ substantially" holds;
  - Llama 3's printed constants at 3.8e25 FLOP: about 1.05e13 tokens against the stated 1.655e13;
  - the MiniCPM and Sardana fit ranges;
  - the Porian FLOP grid.
- **Validation.** After editing, I ran `load_selected` on every edited file. It passes.

**Porian check (as requested).** The paper names three factors behind the Kaplan–Chinchilla gap: last-layer computational cost, warmup duration, and scale-dependent optimizer tuning. It explicitly finds learning-rate decay not essential: the final, Chinchilla-matching step uses a constant learning rate (Sec. 3.4–3.5, abstract). The YAML's constants, quotes and dispute note already said this, as do the related caveats in kaplan2020, hoffmann2022 and deepseek2024llm. Only the expert prose implied that the decay was kept. That is now fixed (finding 04).

## Findings by severity
| Severity | Count | Fixed | Needs decision |
|---|---|---|---|
| critical | 0 | 0 | 0 |
| major | 3 | 3 | 0 |
| minor | 17 | 12 | 5 |
| nit | 0 | 0 | 0 |

Sources with at least one critical or major finding: **hoffmann2022, ye2024mixing** (2 of 19).

## Findings (one line each)
1. **major** hoffmann2022 approach1-a/approach2-a `flop_convention` "C = 6ND" → full App. F FLOP count (only the Approach 3 frontier uses 6ND). Fixed.
2. minor besiroglu2024 replication `flop_convention` "C = 6ND" is not stated in the replication → "not stated". Fixed.
3. minor besiroglu2024 `fit_method` omitted the dropped five outliers and the BFGS optimizer. Fixed.
4. minor porian2024 expert prose implied that the final step keeps the cosine decay; that step uses a constant learning rate. Fixed.
5. minor porian2024 caveat said Pearce & Song worked "through parameter counting alone"; they also count FLOPs and run learning-rate experiments. Fixed.
6. minor porian2024 setup notes: "grid doubles from its smallest to its largest budget" was ambiguous, and grid points at the edge of the model grid are left out of the fit. Fixed.
7. minor pearce2024 caveat said the analysis "does not consider" warmup; its limitations do mention warmup. Reworded to "does not identify as a cause" and added `self` to the citations. Fixed.
8. minor sardana2023 expert prose drew "overestimate" from rising exponents with "so"; the paper's reason is flatter curves overall. Fixed.
9. minor hestness2017 image-resnet-xent summary compared exponents across metrics, which the paper cautions against. Fixed.
10. minor hestness2017 model-size-growth `param_def` total → unknown (not stated). Fixed.
11. minor openai2023gpt4 layman text said "both predictions matched"; GPT-4 fell short of the prediction on the easiest HumanEval bucket. Fixed.
12. minor li2025farseer law notes said the target was more than an order of magnitude above the largest fitted model, which conflicts with the Table 4 fit range. The extrapolation used a separate, smaller grid. Fixed.
13. minor ruan2024 expert prose: "top principal components" → "top three". Fixed.
14. **major** ye2024mixing `metric`/`eval_set` described a validation set made of known domains; the headline result is on the Pile validation set for models trained on RedPajama. Fixed.
15. **major** ye2024mixing: the "48% more steps" figure is extrapolated from a training-step scaling law (Fig. 8 caption), not measured. The note and expert prose now say so. Fixed.
16. minor candidates.csv ye2024mixing note "exact form to confirm" is stale. Needs decision (shared file).
17. minor candidates.csv li2025farseer title is missing the "Predictable Scale: Part II," prefix. Needs decision.
18. minor candidates.csv llama3-2024 `first_author` "Llama Team" vs arXiv's Aaron Grattafiori. Needs decision.
19. minor sardana2023 token `fit_range` values are derived from Table 4; they are correct and disclosed, but derived rather than stated. Policy decision.
20. minor hu2024minicpm compute `fit_range` is derived (C = 6ND at the grid corners); it is correct and disclosed. Policy decision.

## Not checked, or checked only partly
- **Figure-only content.** I could not read figures from the cached text. One case matters: openai2023gpt4 reads "at most 10,000x less compute" as "each fitting run used ≤ 1/10,000 of GPT-4's compute". This reading agrees with the abstract ("no more than 1/1,000th" for HumanEval) and with Sec. 3 ("1,000x – 10,000x less"), but I could not confirm it from the Figure 1 axis. I left it unchanged.
- **Coordination items.** As agreed, I did not add hoffmann2022 Table A4 / App. F stats or besiroglu2024 tokens-per-parameter stats, and I did not edit the llama3-2024 A3 caveat. Its arithmetic is correct.
- **Network verification.** I did not run `atlas verify`, as the brief requires. Verdicts for edited setup fields and prose are not affected, because these fields hold no verified values.

## Checked and found correct (no change)
bhagia2024, brandfonbrener2024, choshen2024, deepseek2024llm, gadre2024, hu2024minicpm (apart from the policy item), kaplan2020, llama3-2024 (apart from the candidates row), shukor2025.

In the edited files, every constant, CI/SE, point and quote was correct, for example:
- Chinchilla Eq. 10 and Tables 2–3;
- Epoch Table 1 with its SEs;
- Porian Table 1 (all 11 rows: exponents, intervals, R² and tokens-per-parameter ranges);
- Sardana Tables 1–2;
- Hestness Table 1;
- Farseer Eq. 15 mapped onto the `farseer` form;
- Pearce Table 1 and Sec. 3.

All the issues found were in setup fields, notes and prose.
