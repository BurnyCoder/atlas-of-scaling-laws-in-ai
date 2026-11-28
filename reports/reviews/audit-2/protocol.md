# Audit 2: protocol of an independent audit (pre-registered)

**Author:** Libor "Burny" Burian (audit carried out by Claude Code) · **Date:** 2026-11-28 · **Status:** committed before any audit finding was recorded.

## Why
The atlas claims that every number is traceable to a source and that its analyses are sound. This audit tests that claim independently. Earlier reviews in this folder (`review-1*`, `recheck-*`) are not used as inputs, so that their conclusions cannot anchor this one.

## Scope
Every file that makes a claim:
- **Data:** `data/sources/*.yaml` (135 sources), `data/forms.yaml` and `data/forms.d/`, `data/overview.yaml`, and the notes in `data/candidates.csv`.
- **Analyses:** A1 (METR refit), A2 (Epoch refit), A3 (consistency checks), A4 (exponent panels) and R1 (error rate of the sampled review), meaning their code in `src/atlas/derive.py`, their tests, and the results in `results/`.
- **Verification method:** `src/atlas/verify.py` and `src/atlas/textnorm.py`, and what their verdicts can and cannot establish.
- **Prose:** `README.md`, `reports/**/*.md` (other than past reviews), `reports/paper/paper.md`, `reports/paper/references.bib`, `docs/*.md`, `AGENTS.md`, `CITATION.cff`, `CHANGELOG.md`, the site text (`web/src/views`, `web/src/tools`) and the Hugging Face card (`src/atlas/hf.py`).

## What is checked
1. **Facts.** Every value, symbol, unit, sign, axis, fit range, setup field, functional form, metadata field and quote, checked against the source text (the cached text that `atlas grep` shows; the web when no cached text exists).
2. **Meaning.** That a value means what the atlas says, not merely that it is written somewhere in the source.
3. **Methods.** That statistical and scientific terms are used as in their fields (bootstrap, confidence interval, OLS, Wilson interval, PRISMA, reproduction, power law, compute-optimal, perplexity, reducible loss, doubling time, pass@k, and so on). Also that each test can actually answer the question it is used for.
4. **Hypothesis verdicts.** That each verdict follows from the pre-registered criterion in `reports/preregistration.md` §5–6, and that rounding-based tolerances are applied where §5 requires them.
5. **Sourcing.** That every claim cites a web source or a local results file.

## Severity rubric
| Severity | Meaning |
|---|---|
| critical | A wrong value, sign, symbol, unit, axis or functional form; a fabricated or misattributed claim or quote; or a wrong verdict on a hypothesis. |
| major | A wrong fit range, setup field or metadata field; a prose claim the source does not support; a statistical method used where it cannot answer the question; or an omission that makes a claim misleading. |
| minor | Imprecise wording, a wrong locator, an inconsistent count between documents, or a missing link where one exists. |
| nit | Style only. |

## Finding schema
Each finding is a JSON object in `findings-<batch>.json` with these fields:
- `id`;
- `file`;
- `path` (YAML path or line);
- `severity`;
- `category` (`value`, `meaning`, `metadata`, `quote`, `form`, `range`, `setup`, `prose`, `method`, `statistics`, `sourcing`, `consistency`);
- `claim` (what the file said);
- `evidence` (a source excerpt of at most 15 words, plus its locator and URL);
- `fix` (what was changed, with before and after values);
- `status` (`fixed`, `needs-decision`, `not-fixed` with a reason, or `no-change-needed`).

## Rules
- **Correct, never delete.** Wrong values are replaced by the source's value. A law, constant or quote that cannot be supported is moved to a caveat or logged in `data/screening.yaml` with a reason, not silently dropped.
- **Report, don't correct the sources.** Inconsistencies inside a source are recorded as caveats or A3 findings, never smoothed away.
- **Never adjust data to make a check pass.**
- **Superseded analyses stay documented**, in the experiment learnings files.
- **CPU only.**

## Outcome measure (decided now)
The primary measure is the share of the 135 sources with at least one critical or major finding in their data file. Because every source is checked, this is a census, not a sample. It is a lower bound, since the auditor (an AI agent) does not catch every error. It is computed by script from the findings files into `results/audit2_review.json`, and reported next to review 1's sampled rate, with the differences in method stated.

## What would count against the atlas's main claims
- **Sourcing claim:** a critical finding in a constant that carries a passing verification verdict. This would show that "found in the source" did not establish correctness.
- **A1 or A2 verdict:** a verdict that is not supported by its pre-registered criterion, or a test that cannot reach the conclusion drawn from it.
- **A3 mismatch:** a reported mismatch that disappears within the rounding of the printed values; or, in the other direction, a mismatch whose explanation is contradicted by arithmetic.
