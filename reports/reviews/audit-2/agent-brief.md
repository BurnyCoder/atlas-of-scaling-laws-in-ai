# Audit 2: brief for the re-check agents

Every agent of audit 2 follows this brief and [protocol.md](protocol.md), which sets the severity rubric, the finding schema and the rules. Read both first. You are one of several agents working in parallel on disjoint files.

## Independence
Do not open anything else in `reports/reviews/`: no `review-1*`, no `recheck-*`, and no other agent's `batch-*` or `findings-*` files. The audit must not be anchored on earlier reviews. Read the source texts and the repository's data and code.

## Tools (all offline unless stated)
- **Exact text the verifier uses.** Run from the repository root:
  `.venv/Scripts/python.exe C:/Users/Happy/AppData/Local/Temp/claude/d79d732d2335febd/5b18ef00-2229-43e0-8d71-f6ce0a54b3b4/scratchpad/srcgrep.py <source-id> "<regex>" ["<regex>" ...] [--context 250] [--max 10]`
  - It prints the normalized cached text around each match.
  - Add `--num <value>` to see whether the verifier would find a number in the text.
  - Add `--meta` to print the cached arXiv metadata (title, authors, v1 date, latest version, license).
- **Whole-text read.** Use the same helper with a broad regex. The cache key is the pinned arXiv version or the page URL in the YAML.
- **Web.** Use it only when the cached text is missing or truncated (for example, a blocked page or a figure-only result), or to check a fact that is not in the source. Record the URL you used.
- **Validation without writing anything:**
  `.venv/Scripts/python.exe -c "import sys; sys.path.insert(0,'src'); from atlas.load import load_selected; load_selected(['<id>', ...]); print('ok')"`
  This checks the schema, cross-references, the quote policy, and the no-digits-in-prose rule for the files you name.
- **Field definitions:** `src/atlas/schema.py`. Functional forms: `data/forms.yaml` and `data/forms.d/*.yaml`. Curation rules: `docs/adding-a-source.md` and `AGENTS.md`.
- **Do not run** `uv run atlas build`, `uv run atlas verify` (without `--no-save`), `atlas derive` or `atlas report`. They write shared files that other agents depend on. Use no GPU.

## Checklist for each source YAML
1. **Metadata.** Check title, authors (first author at least), date (arXiv v1 date for arXiv papers; printed date otherwise), `arxiv_version`, license, org, type, `vendor_reported`, tier, `claim_strength` and categories.
2. **Each constant (`params`, `stats`).**
   - The value is written in the source **and means what the atlas says**: right symbol, unit, sign, axis, population of models, and the right row or column of the table.
   - The locator points to where the value is.
   - SE and CI are correct, if any are given.
3. **Form.** The functional form key matches the paper's equation: parameterisation, signs, log base, and whether the law gives reducible or total loss. Each constant maps to the right symbol of the form.
4. **Axes and fit range.**
   - `x` and `other_inputs` have the right units.
   - `fit_range` is the range the source states, not one inferred.
   - `default` values are sensible.
5. **Setup.** Check `metric`, `metric_unit`, `eval_set`, `param_def` (non-embedding, total or active), `compute_unit`, `flop_convention` and `loss_kind`. Where the source does not say, the field should read `unknown` or "not stated", not a guess.
6. **Points.** Values, labels and provenance are right. Table and text points must be written in the source.
7. **Quotes.**
   - Verbatim, with the locator right.
   - Quote limits: 1 quote of ≤15 words unless the license is CC BY, CC BY-SA, CC BY-NC, CC BY-NC-SA or CC0; for those, up to 3 quotes of ≤40 words.
   - The quote is representative of the source, not cherry-picked against it.
8. **Prose.** `summary`, `notes`, `explain.layman`, `explain.expert`, `caveats` and `disputes` must be supported by the source and not overclaim.
   - The words "law", "trend" and "observation" must match the evidence.
   - Templates `{{law.param}}` must resolve to the intended constant.
   - Caveats and disputes cite existing ids, and the cited source really says that.
9. **Candidate row.** Check this source's row in `data/candidates.csv`: the note's numbers and claims against the source. Do not edit `candidates.csv`; report fixes as findings.
10. **Methods.** Statistical or scientific terms must be used as in their field: for example CI vs SE, R², doubling time vs growth factor, pass@k vs majority vote, reducible vs total loss, perplexity vs loss in nats or bits, FLOP conventions, and active vs total parameters.

## Editing rules
- **Edit only the files assigned to you.** For anything else, write a finding with `status: needs-decision` and the exact change you propose. That includes shared files (`data/candidates.csv`, `data/screening.yaml`, `data/forms*.yaml`, `data/names*.yaml`, `data/overview.yaml`) and other agents' files.
- **Correct, never delete.** Replace a wrong value with the source's value and its locator.
  - If a value cannot be supported at all, do not delete the law or constant. Record a finding with `status: needs-decision` and the evidence; the lead auditor decides.
  - Never remove caveats or explanatory content that is correct.
- **No hand-typed numbers in prose fields.** Use templates. Digits are allowed in values, locators, labels and `manual` notes.
- **Values the verifier cannot match.** If a corrected value is in an equation image or figure only, add `manual: {date: 2026-11-28, evidence_url: <url>, note: <where exactly>}`.
- **Never change data to make a check pass.** If the source contradicts itself, record it as a caveat citing `self` and as a finding.
- **Validate after editing.** Run `load_selected` on every file you edited. Keep the YAML style, including anchors and comments.

## Output
Write two files in `reports/reviews/audit-2/`:
1. **`findings-<batch>.json`:** a JSON array of findings in the schema of protocol.md. Include `"source_id"`, and give every edit's before and after values in `fix`. Use severities exactly as the rubric defines them.
2. **`batch-<batch>.md`:** a short report covering:
   - which sources you checked (all of them) and how;
   - a table of findings by severity;
   - each finding in one line;
   - what you could not check and why;
   - the sources you checked and found correct.

Finish with a final message of at most 300 words. List the files you edited, the counts by severity, and the `needs-decision` items with their proposed fix.
