# Audit 2, batch p2-site-forms-docs: functional forms, overview, site text, dataset card, docs

**Agent:** P2 re-check agent (Claude Code), 2026-11-28. Protocol: [protocol.md](protocol.md); brief: [agent-brief.md](agent-brief.md). Findings: [findings-p2-site-forms-docs.json](findings-p2-site-forms-docs.json).

## What was checked and how
- **Forms (32):** every form in `data/forms.yaml` and `data/forms.d/*.yaml`. For each, the users were found with `grep "form: <key>" data/sources/`, and the sympy expression, symbols, `exponents`, `exponent_kind` and log base were compared with the equation in the cached source text (`srcgrep.py`) of every user: Kaplan, Hoffmann/Besiroglu/Sardana/Aghajanyan/Cuervo/Krajewski (Chinchilla form), Henighan, Clark (base ten, from N_c = 10^(d/−a)), Krajewski Eq. 9, Ludziejewski Eq. 1/6 (natural log), Muennighoff Eq. 17, Hernandez Eq. 1.1, Busbridge Eq. 1 and 8 (A′, B′ from Table 6), Khatri (sigmoid midpoint convention), Hilton Eq. 1, Tan Eq. 6/8, Gao Eq. 3, Zheng Eq. 3/4 (log10), Jones (clamped change-point model; Fig. 9 log10 fit), Schaeffer Eq. 2/4, Wu, Sinha Prop. 1, Kim Sec. 4.4, Szot Eq. 4.2 (log2, σ^ν), Yu, Li (Farseer Eq. 3/15), and Qian Eq. 6 for the unused `logistic_log`.
- **Overview:** every tile of `data/overview.yaml`; for multi-law tiles, x/y labels, units, slider defaults and fit ranges were compared by script, and each note against the source YAML and text.
- **Site text:** `web/src/views/*.ts`, `web/src/tools/*.ts`, `web/src/charts/*.ts`, every factual or methodological statement, against `src/atlas/verify.py`, `results/*.json` and the generated data. The exponent-atlas panel grouping was replicated offline. Changes were checked in the dev server (badges, home tile, methodology, exponent panels, Singhi tile axis; no console errors).
- **Dataset card** (`src/atlas/hf.py`), **docs** (`docs/architecture.md`, `docs/adding-a-source.md`), `AGENTS.md`, `CITATION.cff`, `CHANGELOG.md`: commands, paths, fields and behaviour against `src/atlas/cli.py`, `schema.py`, `policy.py`, `forms.py`, `load.py`, `export.py`, the CI workflow and the tests.
- **Checks run:** `tsc --noEmit` (pass), `npm --prefix web test` (41 tests pass), offline `load_all()` (forms, overview prose rule and all sources validate). `atlas build` was not run: the two form-description edits (p2-12, p2-13) need it to regenerate `web/src/generated/forms.ts`.

## Findings by severity
| Severity | Count | Fixed | Needs decision | No change needed |
|---|---|---|---|---|
| critical | 0 | 0 | 0 | 0 |
| major | 6 | 6 | 0 | 0 |
| minor | 18 | 15 | 3 | 0 |
| nit | 4 | 1 | 1 | 2 |

## Findings, one line each
- **p2-01 major (fixed):** source, chapter, sources-table and overview badges counted weak and manual verdicts as "found in source". They now show found/total plus separate weak and manual counts (helper `checksBadge` in `charts/lawChart.ts`).
- **p2-02 major (fixed):** home lede ("checked to appear in its source text") and tile ("found in the source text") were wrong for manual items. The tile now shows 1507/1630 found, 105 weak and 18 manual (computed).
- **p2-03 major (fixed):** methodology said "a passing verdict means the value occurs in the source text". Now it defines found (anywhere in the text, not at the locator), weak and manual.
- **p2-04 major (fixed):** methodology called the review sample random and gave a Wilson interval without caveat. Now it says the ids were reconstructed afterwards, so the sample's randomness cannot be verified.
- **p2-05 major (fixed):** HF card had the same two problems ("checked by machine", "random sample"). It now defines every verification value and states the reconstruction.
- **p2-06 minor (fixed):** methodology said "affected batches re-checked", while the changelog and card say every batch. Aligned to "every curation batch".
- **p2-07 major (fixed):** the exponent atlas pooled optimal model size, optimal training examples, parameters per token, solutions and verifications in one "relative to reference" panel. Growth panels with relative units are now keyed by label.
- **p2-08 minor (fixed):** Aghajanyan perplexity exponents were shown in the "loss above its floor" panels. They now have their own perplexity panels.
- **p2-09 minor (fixed):** the Singhi overview tile labelled both curves "Optimal number of solutions". A tile with differing y labels now titles the axis by unit, with "see legend".
- **p2-10 minor (fixed):** the overview legend omitted the dotted "fitted range not stated" style.
- **p2-11 minor (fixed):** the Porian note called every step "a correction to the training setup". Step 2 is accounting, and the learning-rate decay step barely moves the slope; the note was rewritten.
- **p2-12 minor (fixed):** the Farseer form comment presented atlas indices as the paper's Eq. 3; the paper swaps the floor and exponent indices. The comment and description were fixed; curves are unchanged.
- **p2-13 nit (fixed):** the `power_law_scale` description said it is used only for allocation rules.
- **p2-14 minor (fixed):** the trends tool had no labels for fits A2d and A2e.
- **p2-15 minor (fixed):** the consistency-check sentence said the constants "must reproduce" values, while mismatches are reported, not enforced.
- **p2-16 minor (fixed):** architecture.md: overclaiming intro, "writes derived results", derive choices, overview route and dotted lines.
- **p2-17 minor (fixed):** adding-a-source.md misstated which arXiv metadata `verify` compares.
- **p2-18 minor (fixed):** adding-a-source.md and AGENTS.md omitted the required `exponent_kind`.
- **p2-19 minor (fixed):** the locator-kind list was missing `page` and `dataset`.
- **p2-20 minor (fixed):** the prose-rule scope was ambiguous ("notes"). It now names law notes and overview notes, says `setup.notes` is unchecked, and defines verdicts in AGENTS.md.
- **p2-21 minor (fixed):** the AGENTS.md quote-limit wording omitted CC BY-SA, CC BY-NC and CC BY-NC-SA.
- **p2-22 minor (fixed):** AGENTS.md said reports/experiments covers A1 to A3; it also has A4 and R1.
- **p2-23 minor (needs decision):** `web/src/ui/parts.ts` per-item badge reads "found in source text, weak context" for weak verdicts.
- **p2-24 nit (needs decision):** `web/src/data.ts` `verificationSummary` is now unused and counts weak and manual as pass.
- **p2-25 minor (needs decision):** `verify.py` records a common number with a `manual` note as "found" even when the context check fails. This affects 6 items (henighan2020 alphas, and jones2021 `c`, matched only in a bibliography page range).
- **p2-26 minor (needs decision):** the preregistration's A4 says panels split "by y metric", but loss-decay panels pool loss metrics; deviation D5 should say so.
- **p2-27 nit (no change):** all 32 forms are correct; no form change would alter a curve.
- **p2-28 nit (no change):** the overview overlays are comparable, and the notes other than Porian's are right.

## Could not check
- The claim that every batch was re-checked rests on commit 44520a3 and the names of the re-check files; their content was not opened, per the independence rule.
- `logistic_log` and `exponentiated_power_law` have no users. Qian's log base in Eq. 6 is not stated, so `logistic_log`'s natural log cannot be confirmed; no curve is drawn.
- Whether Krajewski's N is total or active parameters, and Aghajanyan's perplexity reading, belong to the source agents. The overview notes are consistent with the current YAMLs.

## Checked and found correct
All 32 functional forms (expressions, symbols, exponent kinds, log bases). `CITATION.cff`. The compute-optimal tool (closed form matches Hoffmann et al. Eq. 4 and the pretraining-only filter), the time-horizons and compute-trends text against `results/a1_metr.json` and `a2_epoch.json`, the glossary, the provenance legend, the fit-range and extrapolation text, the atlas map, and the source and chapter page structure.
