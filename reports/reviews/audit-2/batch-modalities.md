# Audit 2, batch "modalities": re-check report

**Date:** 2026-11-28 · **Agent:** Claude Code (re-check agent, audit 2) · **Protocol:** [protocol.md](protocol.md), [agent-brief.md](agent-brief.md) · **Findings:** [findings-modalities.json](findings-modalities.json)

## What was checked and how
All 14 sources of the batch were checked in full: aghajanyan2023, baniodeh2025, cheng2024protein, cherti2022, cuervo2024, ghorbani2021, henighan2020, liang2024dit, lin2024imitation, openai2024sora, yu2026weather, zhai2021vit, zhai2024hstu and zhang2024wukong.

- **Source text.** Each source was read in the normalized cached text that `atlas verify` uses: the arXiv HTML of the pinned version, or the fetched page plus its embedded page data for the Sora post. The text was dumped with the brief's helper and read section by section (abstract, method, results, tables, captions, limitations).
- **Fields checked.** For every source, the checklist in the brief: metadata against the cached arXiv metadata, then every constant, stat, form, axis, fit range, setup field, quote (verbatim match, word limit, license), prose field, caveat citation and `data/candidates.csv` row.
- **Arithmetic** was recomputed where a claim depends on it: the corners of the Chinchilla-form fits, the protein allocation crossover, the Wukong sign question, and yu2026weather's ten-times-data claim (10^0.51 = 3.24, consistent with the stated 3.2).
- **Web** was used three times:
  - the v1 HTML of arXiv 2410.08184, for its affiliations and equation numbering;
  - metaseq's `cross_entropy.py`, for the unit of logged losses;
  - Hoffmann et al.'s Eq. 11, read in the repository's own cached text.
- **Validation.** Every edited file was re-validated with `load_selected`, which passed. Verdicts stay fresh, because no quote, constant, stat or point value was changed; verification hashes only those.

## Findings by severity
| Severity | Count | Fixed | Needs decision | No change needed |
|---|---|---|---|---|
| critical | 0 | 0 | 0 | 0 |
| major | 8 | 8 | 0 | 0 |
| minor | 16 | 13 | 3 | 0 |
| nit | 2 | 1 | 0 | 1 |

**Sources with at least one critical or major finding in their data file: 5 of 14.** These are aghajanyan2023, cheng2024protein, cuervo2024, ghorbani2021 and liang2024dit. No constant value was wrong in any source of this batch.

## Findings, one line each
1. **modalities-01, aghajanyan2023, minor, needs-decision.** Evidence on the perplexity reading:
   - Eq. 3 as printed subtracts L_i, while Hoffmann et al. subtract log L_i.
   - The paper's prose and the Table 1 caption call the fit a loss law; the Table 3 caption links the parameters to perplexity.
   - Eq. 3 has other typos (b and beta lack the subscript j; "seven parameters" for a five-parameter form).
   - Units are never stated, and metaseq logs losses in bits.
   - The caveat bounds against the shared vocabulary of 2^16, while A3 uses a 2^20 ceiling, so the two disagree on whether text is implausible.
   - The caveat itself was left for the lead.
2. **modalities-02, aghajanyan2023, major.** The metric and eval_set claimed a held-out split, which the paper never states. Both now read "not stated".
3. **modalities-03, aghajanyan2023, minor.** The tokenizer was described as modality-specific; the paper uses one unified vocabulary.
4. **modalities-04, aghajanyan2023, minor.** Caveat 1 said "its own tokenizer". Reworded to "its own kind of tokens"; the shared vocabulary is noted.
5. **modalities-05, aghajanyan2023, minor.** The code summary said "irreducible loss", which conflicts with the atlas's own perplexity reading. It now says "fitted floor E".
6. **modalities-06, baniodeh2025, minor.** Added the flop_convention that App. A states.
7. **modalities-07, baniodeh2025, minor.** The sum-of-exponents caveat assumes C proportional to N·D. App. A also counts attention terms that do not scale with N; a sentence on this was added.
8. **modalities-08, baniodeh2025, minor.** "Attribute" changed to "hypothesize", the paper's own word.
9. **modalities-09, baniodeh2025, nit.** The dataset-hours note now also gives Table 1's precise figure.
10. **modalities-10, baniodeh2025, minor, needs-decision.** The candidates.csv row has the wrong tier (catalog), a truncated title and a stale note.
11. **modalities-11, cheng2024protein, major.** The layman text said the masked objective "wants much bigger models and relatively little data". Within the fitted range, MLM-optimal models are smaller and use more data than CLM. Rewritten in terms of growth with budget.
12. **modalities-12, cheng2024protein, major.** Caveat 2 said MLM puts "far more of the budget into model size". That is true only of the exponent. Rewritten, with the crossover beyond the fit range noted.
13. **modalities-13, cherti2022, minor.** The retrieval metric said "image-text retrieval"; the exponents come from the image-retrieval panels of Figure 1(b).
14. **modalities-14, cuervo2024, major.** The unigram law's N fit range ended at 8.23e8 (inherited); the paper states models only up to 309M. Now [2.0e7, 3.09e8].
15. **modalities-15, cuervo2024, major.** The unigram notes said the token range was "not stated", but Sec. 4.4 states 740M to 6.31B tokens. Added D fit_range [7.4e8, 6.31e9]. A3's corner check will now include this law (1.87 at the corner, plausible).
16. **modalities-16, cuervo2024, minor.** eval_set refined: held-out test sets, excluding sTinyStories.
17. **modalities-17, cuervo2024, minor.** The ratio of exponents multiplies orders of magnitude of compute; it is not a fixed number of extra orders. The caveat was extended.
18. **modalities-18, cuervo2024, minor.** Added the paper's own Sec. 7 statement that its extrapolations are optimistic.
19. **modalities-19, ghorbani2021, major.** The summary called the 92M and >3B models the fitting range. They are symmetric models that the paper uses only out of sample. Corrected.
20. **modalities-20, ghorbani2021, major.** The expert text said "the fits cover models from about 92M upward". Corrected: the law is fitted on encoder- and decoder-scaling runs and predicts symmetric models out of sample.
21. **modalities-21, henighan2020, minor.** fit_method said "least-squares", which the paper does not state. Reworded.
22. **modalities-22, henighan2020, minor.** The caveat said exponents are comparable only within a modality. Exponents do not depend on the loss unit, and the paper compares them across domains. Reworded.
23. **modalities-23, liang2024dit, major.** The FID law's metric said "Frechet Inception Distance", but the paper uses CLIP features. Its eval_set was inherited from the training-loss setup. Both corrected.
24. **modalities-24, liang2024dit, minor.** The org was incomplete for v1 (ByteDance missing) and differs from v2. Fixed, with a comment giving v2's affiliations.
25. **modalities-25, zhang2024wukong, minor, needs-decision.** The candidates.csv note "figures only" is stale, because a printed fit exists.
26. **modalities-26, zhang2024wukong, nit, no change needed.** Recomputed the sign inference: a negative exponent reproduces Table 5 within 0.045, and the caveat holds.

## What could not be checked, and why
- **aghajanyan2023 Eq. 2.** It is rendered as an image in the arXiv HTML. Its exact parameterisation, and whether L_i in Eq. 3 is in nats or bits, cannot be read from the text. Settling the perplexity reading would need the authors' code or data.
- **Values shown only in figures** were not checked numerically. These are:
  - the per-test-set exponents in ghorbani2021;
  - the robot-data exponents in lin2024imitation (Figure 5);
  - the saturating-fit constants in zhai2021vit;
  - the compute-scaling plot in zhai2024hstu;
  - the Sora videos.
  The atlas records none of them as numbers.
- **liang2024dit.** The FID reference set is not described in the main text. A keyword search of the cached text around "FID" did not find it either, but the appendix was not read in full.
- **Tests.** The repository test suite was not run in this batch, at the lead's direction. The A3 results file will change for cuervo2024/speech-unigram once the lead regenerates it.

## Sources checked and found correct (no finding)
- **lin2024imitation.** Stats, fit range [1, 32] (2^m from a pool of 32), quotes and caveats are all supported.
- **openai2024sora.** The base, 4x and 32x captions match the embedded page data, and the quote is verbatim.
- **yu2026weather.** The Table 1 exponents, the Sec. 3.1 range and both quotes are correct. The existing caveat on the 0.30 lower end is accurate, and 10^0.51 = 3.24 is consistent with "up to 3.2x".
- **zhai2021vit.** 90.45% and 84.86% are correct, the quote is from Sec. 2.2, and the double-saturating description matches the paper.
- **zhai2024hstu.** 1.5T, 12.4% (Table 7 E-Task), 4.4% (C-Task) and the saturation near 200B are correct; the quotes are verbatim.

In the sources that do have findings, every constant also matched its table or equation:
- aghajanyan2023 Table 1, all 35 values;
- cheng2024protein Tables 2 and 3;
- cherti2022 Sec. 4.1 and 4.2;
- cuervo2024 Tables 4 and 5;
- henighan2020 Table 1;
- liang2024dit Eqs. (7) to (10) of v2;
- baniodeh2025 Sec. 4;
- zhang2024wukong Sec. 7.2.
