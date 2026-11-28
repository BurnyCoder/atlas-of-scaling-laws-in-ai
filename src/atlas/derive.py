"""Pre-registered reproductions of published trend estimates from released data (CPU only).

Global context: reports/preregistration.md §6 and reports/planned-runs.md fix these analyses before
they were run.
* A1: METR's doubling time of the 50% time horizon, refitted from METR's CC-BY data file
  (data/external/metr/benchmark_results_1_1.yaml), plus sensitivity to the fit window and filters.
* A2: Epoch AI's growth rate of training compute of notable models (4.1x/year, 90% CI 3.7-4.6 in
  https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year), refitted from
  Epoch's CC-BY CSV (data/external/epoch/notable_ai_models.csv).
Both fit ordinary least squares to the log of the quantity against calendar time and bootstrap over
data points (10,000 resamples, seed 20261128). Results go to results/a1_metr.json and
results/a2_epoch.json; the site and reports read them from there.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import logging
import math
from pathlib import Path
from typing import Any

import numpy as np

from atlas.datasets import decimal_year
from atlas.load import ROOT
from atlas.yamlio import load_yaml

log = logging.getLogger(__name__)

SEED = 20261128
N_BOOT = 10_000
DAYS_PER_YEAR = 365.25
METR_FILE = ROOT / "data" / "external" / "metr" / "benchmark_results_1_1.yaml"
EPOCH_FILE = ROOT / "data" / "external" / "epoch" / "notable_ai_models.csv"
RESULTS = ROOT / "results"
SIXTEEN_HOURS_MIN = 16 * 60  # METR: measurements above 16 hours are unreliable (excluded from its fit)


def ols_slope(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Least-squares slope and intercept of y on x (numpy.polyfit, degree 1)."""
    slope, intercept = np.polyfit(np.asarray(x, float), np.asarray(y, float), 1)
    return float(slope), float(intercept)


def bootstrap_slopes(x: np.ndarray, y: np.ndarray, n: int = N_BOOT, seed: int = SEED) -> np.ndarray:
    """Slopes of OLS refits on n resamples of the (x, y) pairs with replacement.

    Resamples where every x is identical (no slope defined) are drawn again.
    """
    x, y = np.asarray(x, float), np.asarray(y, float)
    rng = np.random.default_rng(seed)
    out = np.empty(n)
    i = 0
    while i < n:
        idx = rng.integers(0, x.size, x.size)
        if np.ptp(x[idx]) == 0:
            continue
        out[i] = np.polyfit(x[idx], y[idx], 1)[0]
        i += 1
    return out


def percentile_ci(samples: np.ndarray, level: float) -> tuple[float, float]:
    """Central percentile interval of bootstrap samples."""
    tail = (1 - level) / 2 * 100
    lo, hi = np.percentile(samples, [tail, 100 - tail])
    return float(lo), float(hi)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------------------------
# A1: METR time-horizon doubling time
# ---------------------------------------------------------------------------------------------


def metr_points(sota_only: bool, max_minutes: float | None, since: dt.date | None) -> list[dict[str, Any]]:
    """Models from METR's file with release date and p50 horizon (minutes), filtered."""
    data = load_yaml(METR_FILE)
    rows = []
    for model, record in data["results"].items():
        release = record["release_date"]
        release = release if isinstance(release, dt.date) else dt.date.fromisoformat(str(release))
        metrics = record["metrics"]
        p50 = float(metrics["p50_horizon_length"]["estimate"])
        if sota_only and not metrics.get("is_sota"):
            continue
        if max_minutes is not None and p50 > max_minutes:
            continue
        if since is not None and release < since:
            continue
        rows.append({"model": model, "release": release.isoformat(), "t": decimal_year(release), "p50_minutes": p50})
    return sorted(rows, key=lambda r: r["t"])


def doubling_fit(rows: list[dict[str, Any]], level: float = 0.95) -> dict[str, Any]:
    """Doubling time (days) of p50 from OLS of log2(p50) on decimal year, with bootstrap CI."""
    t = np.array([r["t"] for r in rows])
    y = np.log2([r["p50_minutes"] for r in rows])
    slope, intercept = ols_slope(t, y)  # doublings per year
    slopes = bootstrap_slopes(t, y)
    positive = slopes[slopes > 0]
    lo_s, hi_s = percentile_ci(slopes, level)
    t0 = float(t.mean())
    return {
        "n": len(rows),
        "doublings_per_year": slope,
        "doubling_days": DAYS_PER_YEAR / slope,
        # Larger slope = shorter doubling time, so the slope interval's ends swap.
        "doubling_days_ci": [DAYS_PER_YEAR / hi_s, DAYS_PER_YEAR / lo_s] if lo_s > 0 else [DAYS_PER_YEAR / hi_s, math.inf],
        "ci_level": level,
        "share_of_bootstrap_with_positive_slope": float(positive.size / slopes.size),
        # Line for plotting in the exponential_doubling form: y = y_0 * 2^((t - t_0) / T_d), t in years.
        "line": {"y_0": float(2 ** (intercept + slope * t0)), "t_0": t0, "T_d": 1 / slope},
        "models": [r["model"] for r in rows],
    }


def run_metr() -> dict[str, Any]:
    """A1 main window and pre-registered sensitivity variants."""
    stored = load_yaml(METR_FILE)["doubling_time_in_days"]
    configs = {
        "A1a_from_2023_sota_le16h": dict(sota_only=True, max_minutes=SIXTEEN_HOURS_MIN, since=dt.date(2023, 1, 1)),
        "A1b_all_time_sota_le16h": dict(sota_only=True, max_minutes=SIXTEEN_HOURS_MIN, since=None),
        "A1c_from_2024_sota_le16h": dict(sota_only=True, max_minutes=SIXTEEN_HOURS_MIN, since=dt.date(2024, 1, 1)),
        "A1d_from_2023_all_models_le16h": dict(sota_only=False, max_minutes=SIXTEEN_HOURS_MIN, since=dt.date(2023, 1, 1)),
        "A1e_from_2023_sota_including_over16h": dict(sota_only=True, max_minutes=None, since=dt.date(2023, 1, 1)),
    }
    fits = {}
    for name, cfg in configs.items():
        rows = metr_points(**cfg)
        fits[name] = {"config": {k: (v.isoformat() if isinstance(v, dt.date) else v) for k, v in cfg.items()}, **doubling_fit(rows)}
        log.info("%s: n=%d doubling %.1f days (95%% CI %.1f-%.1f)", name, rows.__len__(), fits[name]["doubling_days"], *fits[name]["doubling_days_ci"])
    # Is the 2024-onward window really faster than the 2023-onward window? The windows are nested,
    # so their intervals overlap by construction; a paired bootstrap over the 2023-onward models
    # refits both windows on each resample and gives an interval for the difference (post hoc).
    base = metr_points(**configs["A1a_from_2023_sota_le16h"])
    t = np.array([r["t"] for r in base])
    y = np.log2([r["p50_minutes"] for r in base])
    late = t >= decimal_year(dt.date(2024, 1, 1))
    rng = np.random.default_rng(SEED)
    diffs: list[float] = []
    while len(diffs) < N_BOOT:
        idx = rng.integers(0, t.size, t.size)
        sub_idx = idx[late[idx]]
        if np.ptp(t[idx]) == 0 or sub_idx.size < 3 or np.ptp(t[sub_idx]) == 0:
            continue
        s_all = np.polyfit(t[idx], y[idx], 1)[0]
        s_late = np.polyfit(t[sub_idx], y[sub_idx], 1)[0]
        if s_all > 0 and s_late > 0:
            diffs.append(DAYS_PER_YEAR / s_all - DAYS_PER_YEAR / s_late)
    lo, hi = percentile_ci(np.array(diffs), 0.95)
    window_difference = {
        "compared": "A1a (from 2023) minus A1c (from 2024) doubling time, days",
        "point": fits["A1a_from_2023_sota_le16h"]["doubling_days"] - fits["A1c_from_2024_sota_le16h"]["doubling_days"],
        "ci95": [lo, hi],
        "excludes_zero": bool(lo > 0 or hi < 0),
        "pre_registered": False,
    }
    main = fits["A1a_from_2023_sota_le16h"]
    ref = stored["from_2023_on"]
    within = ref["ci_low"] <= main["doubling_days"] <= ref["ci_high"]
    return {
        "analysis": "A1",
        "question": "Can METR's doubling time of the 50% time horizon be reproduced from its released data?",
        "data_file": str(METR_FILE.relative_to(ROOT).as_posix()),
        "data_sha256": sha256(METR_FILE),
        "method": "OLS of log2(p50 minutes) on release date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 95% percentile interval",
        "metr_stored_estimates_days": stored,
        "fits": fits,
        "post_hoc": ["A1e_from_2023_sota_including_over16h", "window_difference"],
        "not_run": {"release_vs_evaluation_date": "the released file has release dates only, no evaluation dates"},
        "window_difference": window_difference,
        "reproduction": {
            "compared": "A1a vs METR from_2023_on",
            "our_days": main["doubling_days"],
            "metr_days": ref["point_estimate"],
            "metr_ci_days": [ref["ci_low"], ref["ci_high"]],
            "within_metr_ci": within,
            "verdict": "reproduced (computational)" if within else "not reproduced (method difference, see notes)",
            "note": "A computational reproduction: the same least-squares computation on METR's own per-model estimates, not an independent measurement. METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models.",
        },
    }


# ---------------------------------------------------------------------------------------------
# A2: Epoch AI training-compute growth
# ---------------------------------------------------------------------------------------------


def epoch_rows(since: dt.date, until: dt.date | None, frontier_only: bool) -> list[dict[str, Any]]:
    """Notable models with a training-compute estimate, filtered by publication date."""
    rows = []
    with EPOCH_FILE.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            text = row.get("Training compute (FLOP)", "").strip()
            date_text = row.get("Publication date", "").strip()
            if not text or not date_text:
                continue
            try:
                compute = float(text)
                day = dt.date.fromisoformat(date_text[:10])
            except ValueError:
                continue
            if day < since or (until and day > until) or compute <= 0:
                continue
            if frontier_only and row.get("Frontier model", "").strip().lower() not in ("true", "yes", "1"):
                continue
            rows.append({"model": row["Model"], "t": decimal_year(day), "compute": compute})
    return sorted(rows, key=lambda r: r["t"])


def running_top(rows: list[dict[str, Any]], k: int = 10) -> list[dict[str, Any]]:
    """Models that were among the k most compute-intensive released so far (a 'running top ten')."""
    kept, seen = [], []
    for r in sorted(rows, key=lambda r: r["t"]):
        seen.append(r["compute"])
        if r["compute"] >= sorted(seen, reverse=True)[:k][-1]:
            kept.append(r)
    return kept


def growth_fit(rows: list[dict[str, Any]], level: float = 0.90) -> dict[str, Any]:
    """Growth factor per year from OLS of log10(compute) on decimal year, with bootstrap CI."""
    t = np.array([r["t"] for r in rows])
    y = np.log10([r["compute"] for r in rows])
    slope, intercept = ols_slope(t, y)
    lo, hi = percentile_ci(bootstrap_slopes(t, y), level)
    t0 = float(t.mean())
    return {
        "n": len(rows),
        "growth_per_year": 10**slope,
        "growth_per_year_ci": [10**lo, 10**hi],
        "ci_level": level,
        "doubling_months": 12 * math.log10(2) / slope,
        "line": {"y_0": float(10 ** (intercept + slope * t0)), "t_0": t0, "T_d": math.log10(2) / slope},
    }


def run_epoch() -> dict[str, Any]:
    """A2 main fit (data cut at the 2024 blog's publication date) and sensitivity variants."""
    blog_date = dt.date(2024, 5, 28)
    configs = {
        "A2a_notable_2010_to_blog_date": dict(since=dt.date(2010, 1, 1), until=blog_date, frontier_only=False),
        "A2b_notable_2010_to_today": dict(since=dt.date(2010, 1, 1), until=None, frontier_only=False),
        "A2c_frontier_2010_to_today": dict(since=dt.date(2010, 1, 1), until=None, frontier_only=True),
    }
    fits = {}
    for name, cfg in configs.items():
        rows = epoch_rows(**cfg)
        fits[name] = {"config": {k: (v.isoformat() if isinstance(v, dt.date) else v) for k, v in cfg.items()}, **growth_fit(rows)}
        log.info("%s: n=%d growth %.2fx/yr (90%% CI %.2f-%.2f)", name, len(rows), fits[name]["growth_per_year"], *fits[name]["growth_per_year_ci"])
    # Epoch's frontier definition: the running top ten by training compute, to the blog's date (post hoc).
    top = running_top(epoch_rows(since=dt.date(2010, 1, 1), until=blog_date, frontier_only=False))
    fits["A2d_running_top10_2010_to_blog_date"] = {"config": {"since": "2010-01-01", "until": blog_date.isoformat(), "selection": "running top ten by training compute"}, **growth_fit(top)}
    # Published values are read from the verified source entry, not typed here (review m28).
    from atlas.load import load_source

    stats = {k: v for law in load_source(ROOT / "data" / "sources" / "sevilla2024compute.yaml").laws for k, v in law.stats.items()}
    published = {"growth_per_year": stats["notable_x_per_year"].value, "ci90": list(stats["notable_x_per_year"].ci)}
    published_frontier = {"growth_per_year": stats["frontier_x_per_year"].value, "ci90": list(stats["frontier_x_per_year"].ci)}
    main = fits["A2a_notable_2010_to_blog_date"]
    within = published["ci90"][0] <= main["growth_per_year"] <= published["ci90"][1]
    frontier = fits["A2d_running_top10_2010_to_blog_date"]
    frontier_within = published_frontier["ci90"][0] <= frontier["growth_per_year"] <= published_frontier["ci90"][1]
    return {
        "analysis": "A2",
        "question": "Can Epoch AI's 4.1x/year growth of notable-model training compute be reproduced from its released CSV?",
        "data_file": str(EPOCH_FILE.relative_to(ROOT).as_posix()),
        "data_sha256": sha256(EPOCH_FILE),
        "method": "OLS of log10(training FLOP) on publication date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 90% percentile interval",
        "published": published,
        "published_frontier": published_frontier,
        "published_source": "https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year",
        "fits": fits,
        "post_hoc": ["A2b_notable_2010_to_today", "A2c_frontier_2010_to_today", "A2d_running_top10_2010_to_blog_date"],
        "frontier_comparison": {
            "compared": "A2d (running top ten to the blog date) vs Epoch's published frontier estimate",
            "our_growth": frontier["growth_per_year"],
            "our_ci90": frontier["growth_per_year_ci"],
            "within_published_ci": frontier_within,
            "verdict": "reproduced" if frontier_within else "not reproduced",
            "pre_registered": False,
        },
        "reproduction": {
            "compared": "A2a vs Epoch's published growth for notable models",
            "our_growth": main["growth_per_year"],
            "within_published_ci": within,
            "verdict": "reproduced" if within else "not reproduced (data revisions or filter differences, see notes)",
            "note": "Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.",
        },
    }


# ---------------------------------------------------------------------------------------------
# A3: internal consistency of extracted constants (values reported in the A3 write-up)
# ---------------------------------------------------------------------------------------------


def chinchilla_optimum(p: dict[str, float], compute: float) -> tuple[float, float]:
    """Compute-optimal (N, D) of L = E + A/N^alpha + B/D^beta under C = 6ND (Hoffmann et al. Eq. 4)."""
    g = (p["alpha"] * p["A"] / (p["beta"] * p["B"])) ** (1 / (p["alpha"] + p["beta"]))
    a, b = p["beta"] / (p["alpha"] + p["beta"]), p["alpha"] / (p["alpha"] + p["beta"])
    return g * (compute / 6) ** a, (compute / 6) ** b / g


VOCAB_CEILING = 2**20  # tokens; a uniform guess over more entries than any tokenizer in the atlas


def run_consistency() -> dict[str, Any]:
    """Recompute derived quantities from the curated constants; tests/test_consistency.py asserts them."""
    from atlas.load import load_all

    laws = {(s.id, law.id): law for s in load_all().sources for law in s.laws}

    def val(src: str, law: str, name: str) -> float:
        item = laws[(src, law)]
        return (item.params.get(name) or item.stats[name]).value

    def consts(src: str, law: str) -> dict[str, float]:
        return {k: val(src, law, k) for k in ("E", "A", "B", "alpha", "beta")}

    params = laws[("hoffmann2022", "approach1-params")].points
    tokens = laws[("hoffmann2022", "approach1-tokens")].points
    chinchilla_c = next(p.x for p in params if p.label == "67B")  # Gopher/Chinchilla budget, Table 3
    out: dict[str, Any] = {"analysis": "A3", "checks": {}}
    checks = out["checks"]
    for label, (src, law) in {
        "hoffmann_printed": ("hoffmann2022", "parametric-loss"),
        "hoffmann_unrounded": ("besiroglu2024", "hoffmann-unrounded"),
        "besiroglu_replication": ("besiroglu2024", "replication-fit"),
    }.items():
        c = consts(src, law)
        n, d = chinchilla_optimum(c, chinchilla_c)
        checks[f"{label}_a_from_constants"] = c["beta"] / (c["alpha"] + c["beta"])
        checks[f"{label}_tokens_per_param_at_chinchilla_budget"] = d / n
    checks["hoffmann_table2_a_approach3"] = val("hoffmann2022", "approach3-a", "a")
    # Table 2 also prints an interval for this exponent, which does not contain the point estimate.
    checks["hoffmann_table2_a_approach3_ci"] = list(laws[("hoffmann2022", "approach3-a")].params["a"].ci)
    checks["besiroglu_printed_a_unrounded"] = val("besiroglu2024", "hoffmann-unrounded", "a_printed")
    checks["besiroglu_printed_a_replication"] = val("besiroglu2024", "replication-fit", "a_printed")
    # Table 3 FLOPs divided by 6ND, the direction of the paper's Table A4 ("Ours/6ND").
    checks["chinchilla_table3_c_over_6nd"] = {p.label: p.x / (6 * p.y * t.y) for p, t in zip(params, tokens)}
    # Pre-registered: DeepSeek's allocation multiplies back to compute (M_opt * D_opt = C).
    checks["deepseek_m_times_d_prefactor"] = val("deepseek2024llm", "m-opt", "k") * val("deepseek2024llm", "d-opt", "k")
    checks["deepseek_m_plus_d_exponents"] = val("deepseek2024llm", "m-opt", "a") + val("deepseek2024llm", "d-opt", "a")
    # Pre-registered: Jones' fitted slope implies the stated test-compute cut per tenfold training.
    checks["jones_test_cut_per_tenfold_from_slope"] = 10 ** (-val("jones2021", "train-test", "a"))
    checks["jones_test_cut_per_tenfold_stated"] = val("jones2021", "train-test", "test_compute_cut_per_tenfold_train_x")
    sens = laws[("khatri2025scalerl", "fit-window-sensitivity")].stats
    asymptotes = [sens[k].value for k in sens if k.startswith("A_window")]
    checks["scalerl_asymptote_spread_across_windows"] = max(asymptotes) - min(asymptotes)
    checks["scalerl_stated_error_margin"] = sens["A_error_margin"].value
    from atlas.datasets import EXTRACTORS

    o1 = laws[("openai2024o1", "test-time")]
    pts = EXTRACTORS[o1.dataset.extractor](ROOT / o1.dataset.file, dict(o1.dataset.options))
    checks["o1_highest_test_time_point_percent"] = max(p.y for p in pts)
    checks["o1_reported_pass1_percent"] = val("openai2024o1", "aime-sampling", "pass1_percent")
    # Plausibility of every Chinchilla-form fit: evaluated in raw parameter and token counts at the
    # largest N and D it was fitted on, the loss it implies must stay below the loss of a uniform guess
    # over the vocabulary. Units are often unstated, so the most lenient reading is used: a loss L in
    # bits is a uniform guess over 2^L tokens, and a fit is flagged only if 2^L exceeds VOCAB_CEILING,
    # larger than any tokenizer in these sources (the largest common vocabularies are of order 2^18,
    # e.g. Gemma's 256k entries, arXiv:2403.08295, Sec. 2). If the atlas draws the form's output as a
    # perplexity (y unit "perplexity", e.g. Aghajanyan et al., whose Eq. 3 fits the log-sum-exp of the
    # terms to the loss itself), the implied loss is log2 of the output; the check also reports what
    # reading the output directly as a loss would give.
    # An earlier heuristic (reducible loss above E) also flagged plausible fits with a small E,
    # e.g. Krajewski et al.'s dense baseline, and was replaced (reports/experiments/a3-consistency/learnings.md).
    bound_bits = math.log2(VOCAB_CEILING)
    corners = {}
    for (src, law_id), law in laws.items():
        if law.form != "chinchilla" or not law.x.fit_range or "D" not in law.other_inputs or not law.other_inputs["D"].fit_range:
            continue
        p = {k: law.params[k].value for k in ("E", "A", "B", "alpha", "beta")}
        n_max, d_max = law.x.fit_range[1], law.other_inputs["D"].fit_range[1]
        reducible = p["A"] / n_max ** p["alpha"] + p["B"] / d_max ** p["beta"]
        total = p["E"] + reducible
        perplexity = law.y.unit == "perplexity"
        loss_bits_lenient = math.log2(total) if perplexity else total
        corners[f"{src}/{law_id}"] = {
            "N_max": n_max, "D_max": d_max, "E": p["E"], "reducible_at_corner": reducible, "total_at_corner": total,
            "ratio_to_E": reducible / p["E"] if p["E"] else math.inf,
            "drawn_as": "perplexity" if perplexity else "loss",
            "implausible": bool(loss_bits_lenient > bound_bits),
            "implausible_if_read_as_loss": bool(total > bound_bits),
        }
    checks["chinchilla_form_corner_plausibility"] = corners
    # Llama 3: the printed (alpha, A) should reproduce the token count the paper states for its
    # extrapolation to the flagship budget (Sec. 3.2.1).
    llama = laws[("llama3-2024", "optimal-tokens")]
    stated = next(p for p in llama.points if "extrapolation" in p.label)
    checks["llama3_tokens_from_printed_constants"] = llama.params["k"].value * stated.x ** llama.params["a"].value
    checks["llama3_tokens_stated"] = stated.y
    out["reproduction"] = {"verdict": "computed", "note": "Values recomputed from curated constants; see tests/test_consistency.py for the assertions."}
    return out


def wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson score interval for a binomial share k/n (Wilson 1927; recommended over the Wald
    interval for small n by Brown, Cai and DasGupta 2001, https://doi.org/10.1214/ss/1009213286)."""
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def run_review() -> dict[str, Any]:
    """Error rate of the adversarial review's random sample (review M7): the share of sampled
    sources with at least one critical or major finding in their data file, with a Wilson interval."""
    import re

    reviews = ROOT / "reports" / "reviews"
    sample = json.loads((reviews / "review-1-sample.json").read_text(encoding="utf-8"))
    findings = json.loads((reviews / "review-1-findings.json").read_text(encoding="utf-8"))
    ids = set(sample["sample"])

    def sources(severities: set[str]) -> list[str]:
        named = {m for f in findings if f["severity"] in severities for m in re.findall(r"data/sources/([\w-]+)\.yaml", f["file"])}
        return sorted(named & ids)

    n = len(ids)
    out: dict[str, Any] = {"review": sample["review"], "population": sample["population"], "sample_size": n, "sample_note": sample["note"]}
    for key, severities in {"critical_or_major": {"critical", "major"}, "any_severity": {"critical", "major", "minor"}}.items():
        hit = sources(severities)
        lo, hi = wilson_ci(len(hit), n)
        out[key] = {"sources": hit, "count": len(hit), "share": len(hit) / n, "ci95": [lo, hi], "extrapolated_sources": [lo * sample["population"], hi * sample["population"]]}
    out["reproduction"] = {"verdict": "computed", "note": "Counts are sources in the sample named in a finding's data file; site-level findings are not counted."}
    return out


def run(analysis: str) -> int:
    """Run A1, A2, A3 or all and write results/*.json; returns a process exit code."""
    RESULTS.mkdir(exist_ok=True)
    jobs = {
        "metr": ("a1_metr.json", run_metr),
        "epoch": ("a2_epoch.json", run_epoch),
        "consistency": ("a3_consistency.json", run_consistency),
        "review": ("r1_review.json", run_review),
    }
    for key in jobs if analysis == "all" else [analysis]:
        filename, fn = jobs[key]
        result = fn()
        (RESULTS / filename).write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        log.info("wrote results/%s: %s", filename, result["reproduction"]["verdict"])
    return 0
