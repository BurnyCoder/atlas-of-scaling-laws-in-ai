# Audit 2, batch `efficiency`

**Auditor:** Claude Code (re-check agent), for Libor "Burny" Burian · **Date:** 2026-11-28 · **Protocol:** [protocol.md](protocol.md), [agent-brief.md](agent-brief.md)

## Sources checked (10 of 10)
busbridge2025, clark2022, hernandez2021, krajewski2024, kumar2024, liu2025muon, ludziejewski2025, muennighoff2023, tian2025ling, zhang2024finetune.

**Method.** For each source I dumped the normalized cached arXiv HTML text (the same text and cache key `atlas verify` uses: the pinned version) and read the sections behind every field: the abstract, the setup and method sections, the tables and equations holding constants, the appendices on fitting, FLOP counting and parameter counting, and the listings of experiments. I checked the cached arXiv metadata (title, authors, v1 date, latest version, license) against each YAML. Every constant was matched to its table cell, by row and column. Each functional form in `data/forms.d/effmod.yaml` was compared with the paper's equation, and these were checked numerically:
- Clark: base-ten logs give plausible losses; natural logs do not.
- Ludziejewski: natural logs, since Table 3 reproduces Table 4's mu(E) and nu(E).
- Muennighoff: k = G^2 = 0.051 from Eq. 15.
- Busbridge: a = beta/(alpha+beta) reproduces both allocation exponents.
- Ling: Table 1 gives M_opt x D_opt close to C, and the caveat's base-ten and natural-log leverage values were recomputed.

I also checked prose, caveats, quotes (verbatim text, word limits, representativeness), templates and the `data/candidates.csv` rows. No web access was needed. No GPU was used. Every edited file passes `load_selected`.

## Findings by severity
| Severity | Count | Fixed | Needs decision | Other |
|---|---|---|---|---|
| critical | 0 | 0 | 0 | 0 |
| major | 3 | 3 | 0 | 0 |
| minor | 15 | 12 | 2 | 1 not-fixed |
| nit | 3 | 0 | 2 | 1 no-change-needed |

No constant value was wrong. Every value in `params`, `stats` and `points` matches its source cell.

## Findings (one line each; details in [findings-efficiency.json](findings-efficiency.json))
- **EFF-01 (major, fixed)** busbridge2025 `flop_convention`: "non-embedding FLOPs" was wrong. F(N) is total forward FLOPs, including the vocabulary-projection and attention-context terms, written in non-embedding N (App. H.1, Eqs. 57-69).
- **EFF-02 (minor, fixed)** busbridge2025 `eval_set`: "validation split" was not stated; it now reads validation data with the split unstated.
- **EFF-03 (minor, not-fixed)** busbridge2025 quote: verbatim, but it drops the abstract's condition (many students or an existing teacher). The 15-word limit prevents adding it; explain.layman states it.
- **EFF-04 (minor, fixed)** busbridge2025: the paper gives two different counts for the supervised runs (App. E.2 against Table 6 and App. F.1). Added a caveat citing self; the value stays at the Table 6 count.
- **EFF-05 (minor, fixed)** clark2022 y unit: "nats" is not stated; it now reads negative log-likelihood per token, log base not stated.
- **EFF-06 (minor, fixed)** clark2022 `param_def`: unknown → active. Sec. 2.1 defines N as the parameters any one input interacts with.
- **EFF-07 (nit, no change)** clark2022 fit range uses nominal sizes (15M, 1.3B); the actual counts are slightly larger, and the paper itself uses the nominal names.
- **EFF-08 (minor, fixed)** hernandez2021 `fit_method`: now describes the fit-of-fits on the logit of D_T/(D_F+D_T) (App. C, Eq. C.1).
- **EFF-09 (major, fixed)** krajewski2024 `metric`/`eval_set`: the law is fitted to the smoothed training loss (App. A), not to a held-out C4 evaluation.
- **EFF-10 (minor, fixed)** krajewski2024 `flop_convention`: added that embedding and unembedding FLOPs are excluded (Sec. 6.1).
- **EFF-11 (minor, fixed)** kumar2024 `gamma_i` note: the reading of gamma_i as the activation scale is now marked as atlas inference, since Table 2 does not define it.
- **EFF-12 (nit, needs-decision)** candidates.csv kumar2024 org omits Databricks.
- **EFF-13 (minor, fixed)** ludziejewski2025 `fit_method`/notes: the 30 lowest-loss runs are held out and used in selecting coefficients; the fit was not over "all training runs".
- **EFF-14 (minor, needs-decision)** candidates.csv ludziejewski2025 row: tier and note ("constants not extracted") are stale.
- **EFF-15 (minor, fixed)** muennighoff2023 alpha, beta: added notes that Eq. 17's 0.35 rounds the fitted 0.3526596 (App. B).
- **EFF-16 (minor, fixed)** muennighoff2023: added `x.fit_range` [0, 499], since the fit covers 1 to 500 epochs (Sec. 3.1). The fitted runs and outlier removal are now in setup notes.
- **EFF-17 (minor, fixed)** tian2025ling caveat: the two activation ratios are reconciled. Table 3's expert counts give one with the shared expert excluded and one with it counted (atlas arithmetic).
- **EFF-18 (nit, needs-decision)** candidates.csv tian2025ling note is a stale to-do.
- **EFF-19 (major, fixed)** zhang2024finetune notes: "constants reported only in figures" is false. Table 4 tabulates them.
- **EFF-20 (minor, fixed)** zhang2024finetune `param_def`: total → unknown (not stated).
- **EFF-21 (minor, needs-decision)** zhang2024finetune: the Table 4 constants could be extracted. This needs a new multiplicative form in a shared forms file.

## Could not check
- Values that exist only in figures: none of this batch's constants depend on figures.
- Krajewski Table 2 projections and Ling's Figure 1 leverage map are model outputs. I checked them as printed, not by re-deriving them.
- Ludziejewski Table 4 entries for E = 1 differ by about 0.1 to 0.3% from the values recomputed from the printed Table 3 constants, while other rows agree. This is internal to the paper, within the precision of the printed constants, and does not touch atlas values. It was not pursued further.

## Checked and found correct
- **liu2025muon:** no findings.
- **Correct apart from the findings above:** all metadata (titles, first authors, v1 dates, pinned versions, licenses, orgs); every constant and point in all ten files; all forms; the template targets; the quotes of clark2022, hernandez2021, kumar2024, krajewski2024, ludziejewski2025, muennighoff2023, tian2025ling, zhang2024finetune and liu2025muon; the disputes and the caveat cross-references (clark2022 ↔ krajewski2024, ludziejewski2025, hoffmann2022).
