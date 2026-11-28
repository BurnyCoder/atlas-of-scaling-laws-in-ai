# Audit 2, batch `agents`: re-check report

**Date:** 2026-11-28 · **Scope:** 20 source files in `data/sources/` (agents chapter), their rows in `data/candidates.csv`, and the forms in `data/forms.d/agents.yaml`. Findings: [findings-agents.json](findings-agents.json).

## How the sources were checked
- I checked all 20 sources against the cached text that the verifier uses (scratchpad `srcgrep.py`). For each one I read the abstract, the tables and sections cited in the YAML, and the appendix where setup details live.
- For every constant, stat and point I confirmed the value and its meaning: which table row or column, which model, which benchmark, relative vs absolute, and number of agents vs number of samples.
- I also checked units, axes, fit ranges, setup fields, quotes (verbatim and within license limits), prose, caveats and cross-references, metadata (against `--meta`), the `vendor_reported` flags, and each candidate-row note.
- Where it was useful I recomputed numbers: whether a fitted curve reproduces the paper's own table means, whether a percentage corresponds to a whole number of solved tasks, and how the paper's extrapolations follow from its fitted law.
- Web was used once: Moonshot's research index (https://www.kimi.com/en/blog/), to confirm the two Kimi blog dates (2026-01-27 and 2026-04-20). Both are correct.
- After editing, all 20 files pass `load_selected`.

## Findings by severity
| Severity | Count | Fixed | Needs decision | Not fixed |
|---|---|---|---|---|
| critical | 0 | 0 | 0 | 0 |
| major | 0 | 0 | 0 | 0 |
| minor | 22 | 20 | 2 | 0 |
| nit | 6 | 4 | 0 | 2 |

I found no wrong value, symbol, unit, form or quote in any of the 20 files. Every number in them is in the source and means what the atlas says. The problems are in meaning, setup wording and omitted caveats.

## Findings, one line each
- **agents-01** anthropic2025multiagent: the post does not say whether its 90.2% is relative or in percentage points. The note now says the relative reading is the atlas's interpretation.
- **agents-02** choi2025debatevote: the debate-rounds summary left out the Arithmetics drop, which is as large as the GSM8K drop. Fixed.
- **agents-03** du2023debate: the setup called the ± values "standard errors", but the paper never says what they are. Fixed, and the problem-set size was added.
- **agents-04** du2023debate: added a caveat on three points. Debate uses more model calls than majority voting, so the two are not compute-matched; the problem sets are small; and on GSM8K the debate-vs-vote gap is inside the printed uncertainties.
- **agents-05** kim2025agentsystems: corrected a wrong locator (the log-transform note is under Eq. 1 in Sec. 4.3, not under Table 4) and recorded that team size is fixed per architecture.
- **agents-06** kim2025agentsystems: the regression target was described as "normalized per benchmark", which the paper does not say. Fixed.
- **agents-07** kim2025agentsystems (nit): the agent-count coefficient applies to standardized predictors. Note added.
- **agents-08** kim2025agentsystems: team size is set by architecture, so the turn-count law cannot separate adding agents from changing topology. Caveat added.
- **agents-09** kim2025agentsystems: the message-density fit does not reproduce the hybrid architecture's mean success (it predicts 0.33 against 0.452). Caveat added.
- **agents-10** kimi2026k25report: the report gives 72.7 (Tables 4 and 6) but also 72.8 (Sec. 1) for the same single-agent F1. Noted in the stat.
- **agents-11** kimi2026k25report: the summary repeated the developer's "nearly constant" swarm latency as fact, but the swarm's own time rises from 0.6x to 1.6x. Reworded and attributed to the developer.
- **agents-12** li2024moreagents: the paper never uses "pass@1" for HumanEval; its score is the correctness of one BLEU-selected program. Fixed.
- **agents-13** li2024moreagents: the setup said "test subsets, see App. A", but App. A says nothing about subsets. Fixed.
- **agents-14** li2024moreagents (nit): the paper has no limitations section; the caveat now points to the token-usage section and conclusions.
- **agents-15** li2026mas: the inverted-U summary was stated for all series, but its own Philosophy (AutoGen) series only declines. Fixed.
- **agents-16** li2026subagents: the +14.3-point LoopsBench gain belongs to Claude Code alone, not Codex and Claude Code. Fixed.
- **agents-17** li2026subagents: the caveat called the agent harnesses "closed", but Kimi Code and the Codex CLI are open source. Fixed. Borderline major.
- **agents-18** li2026subagents: added the paper's finding that runtime rose under concurrency.
- **agents-19** qian2024macnet (nit): changed "compute-matched" to "same number of model calls", which is what the paper matched.
- **agents-20** sinha2025horizon: the abstract says "exponential" while the derivation gives hyperbolic growth. Caveat added.
- **agents-21** yang2026diversity (nit): changed "much larger ensembles" to "larger" (40 agents vs 16).
- **agents-22** yang2026diversity: the 8x agent reduction compares a mixed-model team with an average of single-model teams, so diversity is confounded with model strength. Caveat added.
- **agents-23** yuan2026subagents: the peak at a cap of four agents is also the default the authors picked from pilot runs. Added to the caveat.
- **agents-24** zhu2025agentttc: the GPT-4.1-only pass@2 and pass@4 values work out to 98/162 and 112/162 tasks, while every other overall score fits the stated 165. Caveat added.
- **agents-25** candidates.csv, choi2025debatevote: the note says "(quote unverified)", but all quotes now verify. **Needs decision.**
- **agents-26** candidates.csv, zhu2025agentttc: the note says "qualitative", but the atlas records quantitative tables from this source. **Needs decision.**
- **agents-27 / agents-28** (nits, not fixed): two stats are filed under a law with a misleading name, a research-time stat in a token-usage law and Terminal Bench stats in a law about AgentIF-OneDay structure. The values are correct; restructuring would change item paths for no gain.

## Forms
I checked the four forms in `data/forms.d/agents.yaml` (`shifted_power_law`, `linear_in_log`, `horizon_compounding`, `synthapi_composition`) and `logistic_log`, which qian2024macnet references, against the papers' equations: Kim's T and S equations, Sinha's Proposition 1, Szot's Eq. 4.2 and Qian's Eq. 6. The parameterisation, natural vs base-two logs and signs all match. No form findings.

## What I could not check, and why
- kimi2026k25 and kimi2026k26: the benchmark tables on these pages are images or charts that are not in the cached text. The atlas does not use them, and I did not check them.
- Values that the papers show only in figures were not checked: the agent and round curves in Du, the AlphaEvolve ablations, the MacNet scaling curves, the coverage sweep in CodeMonkeys, the pass@k widths in Zhu, and Kimi Figure 8. None of them are recorded as values.
- The internal evaluations of the Anthropic and Moonshot posts are not released.
- The atlas's description of the coding-agent harnesses as open or closed (agents-17) relies on the cached Kimi page and on public knowledge of the Codex CLI. The paper itself says nothing about this.

## Sources checked and found correct (no finding)
- anthropic2025claude4
- ehrlich2025codemonkeys
- kimi2026k25
- kimi2026k26
- novikov2025alphaevolve
- shen2025tti
- szot2026tooluse

In these seven files every value, locator, quote, metadata field and prose claim matches the source. That includes all 20 Table 3 coefficients in szot2026tooluse and the values whose verification verdict is only "weak".
