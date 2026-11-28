"""Regenerate the numeric parts of README.md and reports/ from data and results files.

Global context: every number in the README, the reports and the paper must come from a script
that reads results files (project rule). Markdown files contain marked blocks

    <!-- BEGIN atlas:<name> -->  ...generated...  <!-- END atlas:<name> -->

and `uv run atlas report` replaces each block's body with the output of the generator `<name>`
below. Prose around the blocks is hand-written and must not restate the generated numbers.
"""

from __future__ import annotations

import json
import logging
import re
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from atlas.load import ROOT, load_all
from atlas.schema import CATEGORY_TITLES
from atlas.verify import load_verdicts

log = logging.getLogger(__name__)

RESULTS = ROOT / "results"
TARGETS = ["README.md", "docs/sources.md", "reports/summary.md", "reports/progress.md", "reports/literature-review.md", "reports/state-of-the-art-review.md"]
_BLOCK = re.compile(r"(<!-- BEGIN atlas:(?P<name>[a-z0-9\-]+) -->\n)(?P<body>.*?)(<!-- END atlas:(?P=name) -->)", re.S)


def _json(name: str) -> dict | None:
    path = RESULTS / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _table(header: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ generators


def block_a1_results() -> str:
    r = _json("a1_metr.json")
    if not r:
        return "_Not run yet: `uv run atlas derive metr`._\n"
    rows = [[k, f["n"], f"{f['doubling_days']:.1f}", f"{f['doubling_days_ci'][0]:.1f} – {f['doubling_days_ci'][1]:.1f}"] for k, f in r["fits"].items()]
    stored = r["metr_stored_estimates_days"]
    rows.append(["METR stored estimate, from 2023 on", "", f"{stored['from_2023_on']['point_estimate']:.1f}", f"{stored['from_2023_on']['ci_low']:.1f} – {stored['from_2023_on']['ci_high']:.1f}"])
    rows.append(["METR stored estimate, all time (stitched)", "", f"{stored['all_time_stitched']['point_estimate']:.1f}", ""])
    return _table(["Fit", "Models", "Doubling time (days)", "95% CI"], rows) + f"\nData sha256 `{r['data_sha256']}`. Method: {r['method']}.\n"


def block_a1_window() -> str:
    r = _json("a1_metr.json")
    if not r or "window_difference" not in r:
        return "_Not run yet._\n"
    w = r["window_difference"]
    verdict = "excludes zero" if w["excludes_zero"] else "includes zero, so the two windows are not statistically distinguishable"
    return f"Post hoc, paired bootstrap: {w['compared']}: {w['point']:.1f} days (95% CI {w['ci95'][0]:.1f} to {w['ci95'][1]:.1f}); the interval {verdict}.\n"


def block_a2_frontier() -> str:
    r = _json("a2_epoch.json")
    if not r or "frontier_comparison" not in r:
        return "_Not run yet._\n"
    f, pub = r["frontier_comparison"], r["published_frontier"]
    return f"Post hoc: {f['compared']}: ×{f['our_growth']:.2f}/year (90% CI {f['our_ci90'][0]:.2f}–{f['our_ci90'][1]:.2f}) vs published ×{pub['growth_per_year']} ({pub['ci90'][0]}–{pub['ci90'][1]}): **{f['verdict']}**.\n"


def block_a1_verdict() -> str:
    r = _json("a1_metr.json")
    if not r:
        return "_Not run yet._\n"
    rep = r["reproduction"]
    return (
        f"**{rep['verdict'].capitalize()}.** Refit {rep['our_days']:.1f} days vs METR {rep['metr_days']:.1f} days "
        f"(METR 95% CI {rep['metr_ci_days'][0]:.1f}–{rep['metr_ci_days'][1]:.1f}). {rep['note']}\n"
    )


def block_a2_results() -> str:
    r = _json("a2_epoch.json")
    if not r:
        return "_Not run yet: `uv run atlas derive epoch`._\n"
    rows = [[k, f["n"], f"{f['growth_per_year']:.2f}", f"{f['growth_per_year_ci'][0]:.2f} – {f['growth_per_year_ci'][1]:.2f}", f"{f['doubling_months']:.1f}"] for k, f in r["fits"].items()]
    rows.append(["Epoch AI, published (2024)", "", f"{r['published']['growth_per_year']}", f"{r['published']['ci90'][0]} – {r['published']['ci90'][1]}", ""])
    return _table(["Fit", "Models", "Growth per year (×)", "90% CI (×)", "Doubling (months)"], rows) + f"\nData sha256 `{r['data_sha256']}`. Method: {r['method']}.\n"


def block_a2_verdict() -> str:
    r = _json("a2_epoch.json")
    if not r:
        return "_Not run yet._\n"
    rep = r["reproduction"]
    pub = r["published"]
    return f"**{rep['verdict'].capitalize()}.** Refit ×{rep['our_growth']:.2f}/year vs published ×{pub['growth_per_year']}/year (90% CI {pub['ci90'][0]}–{pub['ci90'][1]}). {rep['note']}\n"


def block_a3_findings() -> str:
    r = _json("a3_consistency.json")
    if not r:
        return "_Not run yet: `uv run atlas derive consistency`._\n"
    c = r["checks"]
    rows = [
        ["Chinchilla a = β/(α+β), printed (rounded) constants", f"{c['hoffmann_printed_a_from_constants']:.4f}", f"Table 2 prints {c['hoffmann_table2_a_approach3']}" + (f" with interval {c['hoffmann_table2_a_approach3_ci'][0]}–{c['hoffmann_table2_a_approach3_ci'][1]}, which excludes it" if 'hoffmann_table2_a_approach3_ci' in c else "")],
        ["Chinchilla a = β/(α+β), unrounded constants", f"{c['hoffmann_unrounded_a_from_constants']:.4f}", f"Besiroglu et al.'s transcription (their Table 1): {c['besiroglu_printed_a_unrounded']}"],
        ["Replication a = β/(α+β)", f"{c['besiroglu_replication_a_from_constants']:.4f}", f"printed: {c['besiroglu_printed_a_replication']}"],
        ["Tokens per parameter at Chinchilla budget: printed constants", f"{c['hoffmann_printed_tokens_per_param_at_chinchilla_budget']:.1f}", "replication paper: approximately 70"],
        ["Tokens per parameter at Chinchilla budget: unrounded constants", f"{c['hoffmann_unrounded_tokens_per_param_at_chinchilla_budget']:.1f}", "replication paper: approximately 70"],
        ["Tokens per parameter at Chinchilla budget: replication fit", f"{c['besiroglu_replication_tokens_per_param_at_chinchilla_budget']:.1f}", "replication paper: around 20"],
        ["ScaleRL asymptote spread across fit windows", f"{c['scalerl_asymptote_spread_across_windows']:.3f}", f"stated margin ±{c['scalerl_stated_error_margin']}"],
        ["o1 highest digitized test-time point (%)", f"{c['o1_highest_test_time_point_percent']:.2f}", f"text: {c['o1_reported_pass1_percent']}"],
    ]
    if "llama3_tokens_from_printed_constants" in c:
        rows.append(["Llama 3 tokens at the flagship budget from the printed (alpha, A)", f"{c['llama3_tokens_from_printed_constants']:.3g}", f"stated extrapolation: {c['llama3_tokens_stated']:.4g}"])
    rows += [[f"Chinchilla Table 3, C / 6ND for the {label} row", f"{ratio:.3f}", "paper's FLOP count / 6ND: 0.99-1.10 (Table A4)"] for label, ratio in c["chinchilla_table3_c_over_6nd"].items()]
    rows.append(["DeepSeek LLM: product of the allocation prefactors (M_opt D_opt = C)", f"{c['deepseek_m_times_d_prefactor']:.4f}", "Eq. 4 implies 1"])
    rows.append(["DeepSeek LLM: sum of the allocation exponents", f"{c['deepseek_m_plus_d_exponents']:.4f}", "Eq. 4 implies 1"])
    rows.append(["Jones: test-compute cut per tenfold training, from the Fig. 9 slope", f"{c['jones_test_cut_per_tenfold_from_slope']:.1f}", f"text: about {c['jones_test_cut_per_tenfold_stated']:g}"])
    verdict = lambda flag: "implausible: above a uniform guess over 2^20 tokens even in bits" if flag else "plausible"  # noqa: E731
    corner_rows = [
        [law, f"{v['N_max']:.3g}", f"{v['D_max']:.3g}", f"{v['total_at_corner']:.2f}", v.get("drawn_as", "loss"), verdict(v["implausible"]), verdict(v.get("implausible_if_read_as_loss", v["implausible"]))]
        for law, v in sorted(c.get("chinchilla_form_corner_plausibility", {}).items(), key=lambda kv: -kv[1]["total_at_corner"])
    ]
    corners = _table(["Chinchilla-form fit", "largest N fitted", "largest D fitted", "form value there", "drawn as", "verdict as drawn", "verdict if read as a loss"], corner_rows) if corner_rows else ""
    return _table(["Check", "Computed", "Stated in the source"], rows) + ("\n" + corners if corners else "")


def _counts() -> dict:
    atlas = load_all()
    verdicts = load_verdicts(RESULTS / "verification.json")
    statuses = Counter(v["status"] for v in verdicts.values() if v["source_id"] in {s.id for s in atlas.sources})
    return {
        "atlas": atlas,
        "sources": len(atlas.sources),
        "featured": sum(s.tier == "featured" for s in atlas.sources),
        "laws": sum(len(s.laws) for s in atlas.sources),
        "quotes": sum(len(s.quotes) for s in atlas.sources),
        "constants": sum(len(law.params) + len(law.stats) for s in atlas.sources for law in s.laws),
        "forms": len(atlas.forms),
        "statuses": statuses,
    }


def block_atlas_counts() -> str:
    c = _counts()
    checked = sum(c["statuses"].values())
    passing = sum(n for k, n in c["statuses"].items() if k in ("verbatim", "near", "found", "weak", "manual"))
    rows = [
        ["Sources", c["sources"]],
        ["Featured sources (full explorers)", c["featured"]],
        ["Laws and measurements", c["laws"]],
        ["Fitted constants and reported statistics", c["constants"]],
        ["Verbatim quotes", c["quotes"]],
        ["Functional forms (sympy)", c["forms"]],
        ["Checked items passing verification", f"{passing} / {checked}"],
    ]
    return _table(["Quantity", "Count"], rows)


def block_chapter_counts() -> str:
    atlas = load_all()
    rows = []
    for cid, title in CATEGORY_TITLES.items():
        primary = [s for s in atlas.sources if s.categories[0] == cid]
        rows.append([title, len(primary), sum(s.tier == "featured" for s in primary), sum(len(s.laws) for s in primary)])
    return _table(["Chapter", "Sources", "Featured", "Laws"], rows)


# Forms that are a single power law with no floor, saturation or break (review m25).
PURE_POWER_FORMS = {"power_law", "proportional", "power_law_scale", "proportional_decay", "log10_linear", "transfer_effective_data"}


def block_evidence_mix() -> str:
    """Per chapter: vendor-reported sources, laws drawn from a form, and how many of those use a pure
    power law (reviews m24, m25), so the reviews' wording can be checked against counts."""
    atlas = load_all()
    rows = []
    for cid, title in CATEGORY_TITLES.items():
        primary = [s for s in atlas.sources if s.categories[0] == cid]
        drawn = [law for s in primary for law in s.laws if law.form and law.x.symbol]
        pure = sum(law.form in PURE_POWER_FORMS for law in drawn)
        rows.append([title, len(primary), sum(s.vendor_reported for s in primary), len(drawn), pure])
    sources = atlas.sources
    drawn = [law for s in sources for law in s.laws if law.form and law.x.symbol]
    rows.append(["All chapters", len(sources), sum(s.vendor_reported for s in sources), len(drawn), sum(law.form in PURE_POWER_FORMS for law in drawn)])
    return _table(["Chapter (primary)", "Sources", "Vendor-reported", "Laws drawn from a form", "of which a pure power law"], rows)


def block_review_rate() -> str:
    """Error rate of the adversarial review's random sample (results/r1_review.json, review M7)."""
    r = _json("r1_review.json")
    if not r:
        return "_Not run yet: `uv run atlas derive review`._\n"
    rows = [
        [label, f"{v['count']}/{r['sample_size']}", f"{100 * v['share']:.0f}%", f"{100 * v['ci95'][0]:.0f}%–{100 * v['ci95'][1]:.0f}%"]
        for label, v in (("At least one critical or major error in the data file", r["critical_or_major"]), ("At least one finding of any severity", r["any_severity"]))
    ]
    return _table(["Sampled sources", "Count", "Share", "95% Wilson CI"], rows) + f"\nRandom sample of {r['sample_size']} of {r['population']} sources, read against their text for meaning ({r['review']}).\n"


def block_verification_statuses() -> str:
    c = _counts()
    return _table(["Verdict", "Items"], sorted(c["statuses"].items()))


def block_source_list() -> str:
    atlas = load_all()
    rows = []
    for s in sorted(atlas.sources, key=lambda s: (list(CATEGORY_TITLES).index(s.categories[0]), s.date)):
        rows.append([CATEGORY_TITLES[s.categories[0]], f"[{s.title}]({s.url})", s.authors[0] + (" et al." if len(s.authors) > 1 else ""), s.date.isoformat(), s.claim_strength, s.tier])
    return _table(["Chapter", "Source", "First author", "Date", "Claim", "Tier"], rows)


def block_candidate_flow() -> str:
    import csv

    atlas = load_all()
    included = {s.id for s in atlas.sources}
    with (ROOT / "data" / "candidates.csv").open(encoding="utf-8") as handle:
        candidates = list(csv.DictReader(handle))
    cand_ids = {r["id"] for r in candidates}
    # Items left out during curation and re-checking (review M13), counted by stage.
    from atlas.yamlio import load_yaml

    dropped = load_yaml(ROOT / "data" / "screening.yaml")["dropped"]
    stages = Counter(d["stage"] for d in dropped)
    rows = [
        ["Candidates from the seed search", len(candidates)],
        ["Included (candidate ids)", len(cand_ids & included)],
        ["Included sources added during curation (not in the candidate list)", len(included - cand_ids)],
        ["Candidates not included", len(cand_ids - included)],
        *[[f"Items left out within included sources ({stage}; see data/screening.yaml)", n] for stage, n in sorted(stages.items())],
    ]
    return _table(["Stage", "Count"], rows)


GENERATORS: dict[str, Callable[[], str]] = {
    "a1-results": block_a1_results,
    "a1-verdict": block_a1_verdict,
    "a1-window": block_a1_window,
    "a2-frontier": block_a2_frontier,
    "a2-results": block_a2_results,
    "a2-verdict": block_a2_verdict,
    "a3-findings": block_a3_findings,
    "atlas-counts": block_atlas_counts,
    "evidence-mix": block_evidence_mix,
    "review-rate": block_review_rate,
    "chapter-counts": block_chapter_counts,
    "verification-statuses": block_verification_statuses,
    "source-list": block_source_list,
    "candidate-flow": block_candidate_flow,
}


def update_file(path: Path) -> int:
    """Replace every known block in `path`; returns the number of blocks updated."""
    text = path.read_text(encoding="utf-8")
    count = 0

    def _sub(m: re.Match[str]) -> str:
        nonlocal count
        gen = GENERATORS.get(m.group("name"))
        if gen is None:
            log.warning("%s: unknown block %s", path.name, m.group("name"))
            return m.group(0)
        count += 1
        return m.group(1) + gen() + m.group(4)

    new = _BLOCK.sub(_sub, text)
    if new != text:
        path.write_text(new, encoding="utf-8", newline="\n")
    return count


def run() -> int:
    """Update all report targets plus every reports/experiments/**/*.md."""
    paths = [ROOT / t for t in TARGETS] + sorted((ROOT / "reports" / "experiments").rglob("*.md"))
    for path in paths:
        if path.exists():
            n = update_file(path)
            if n:
                log.info("updated %d blocks in %s", n, path.relative_to(ROOT))
    return 0
