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
from collections import Counter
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


def chow_predictive_test(t_fit: np.ndarray, y_fit: np.ndarray, t_new: np.ndarray, y_new: np.ndarray) -> dict[str, Any]:
    """Chow's predictive-failure ("forecast") test: do the n_new extra points follow the straight line
    fitted to the other n_fit points?

    Chow (1960), "Tests of Equality Between Sets of Coefficients in Two Linear Regressions",
    Econometrica 28(3):591-605, https://doi.org/10.2307/1910133 (the second test, meant for a group too
    small to fit its own regression). With k = 2 coefficients (intercept, slope):
        F = ((RSS_pooled - RSS_fit) / n_new) / (RSS_fit / (n_fit - k))  ~  F(n_new, n_fit - k) under H0,
    assuming independent, normal residuals of equal variance. The p-value is the upper tail of F
    (scipy.stats.f.sf, https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f.html).
    """
    from scipy import stats

    def rss(x: np.ndarray, y: np.ndarray) -> float:
        coef = np.polyfit(x, y, 1)
        return float(((y - np.polyval(coef, x)) ** 2).sum())

    t_fit, y_fit, t_new, y_new = (np.asarray(a, float) for a in (t_fit, y_fit, t_new, y_new))
    n_fit, n_new, k = t_fit.size, t_new.size, 2
    rss_fit = rss(t_fit, y_fit)
    rss_pooled = rss(np.r_[t_fit, t_new], np.r_[y_fit, y_new])
    f_stat = ((rss_pooled - rss_fit) / n_new) / (rss_fit / (n_fit - k))
    return {"F": float(f_stat), "df": [n_new, n_fit - k], "p_value": float(stats.f.sf(f_stat, n_new, n_fit - k))}


def prediction_z(t_fit: np.ndarray, y_fit: np.ndarray, t_new: np.ndarray, y_new: np.ndarray, sd_new: np.ndarray) -> list[float]:
    """Residual of each new point from the line fitted to (t_fit, y_fit), in units of its prediction
    standard error plus the point's own measurement error: z = r / sqrt(s^2 (1 + 1/n + (t - t_bar)^2 / Sxx) + sd^2).

    The first term is the textbook standard error of predicting a new observation from a simple linear
    regression (e.g. NIST/SEMATECH e-Handbook of Statistical Methods, Sec. 4.5.2.2,
    https://www.itl.nist.gov/div898/handbook/pmd/section5/pmd522.htm); the second adds the point's
    reported measurement uncertainty, which the Chow test ignores.
    """
    t_fit, y_fit = np.asarray(t_fit, float), np.asarray(y_fit, float)
    coef = np.polyfit(t_fit, y_fit, 1)
    n = t_fit.size
    s2 = float(((y_fit - np.polyval(coef, t_fit)) ** 2).sum()) / (n - 2)
    sxx = float(((t_fit - t_fit.mean()) ** 2).sum())
    out = []
    for t, y, sd in zip(np.asarray(t_new, float), np.asarray(y_new, float), np.asarray(sd_new, float)):
        se = math.sqrt(s2 * (1 + 1 / n + (t - t_fit.mean()) ** 2 / sxx) + sd**2)
        out.append(float((y - np.polyval(coef, t)) / se))
    return out


def sig_digits(value: float) -> int:
    """Significant digits of `value` as stored. Trailing zeros of the printed number cannot be recovered
    (8.0 is stored as 8), so the interval built from this is never narrower than the printed one, which
    is conservative when a check reports a mismatch."""
    digits = f"{abs(value):.15g}".split("e")[0].replace(".", "").lstrip("0").rstrip("0")
    return max(1, len(digits))


def rounding_interval(value: float, sig: int | None = None) -> tuple[float, float]:
    """The interval of values that round to `value` at `sig` significant digits (half a unit in the last
    place either side). Protocol section 5 requires consistency 'within the rounding of the source'."""
    sig = sig or sig_digits(value)
    half = 0.5 * 10 ** (math.floor(math.log10(abs(value))) - sig + 1)
    return value - half, value + half


def interval_range(fn: Any, **values: float | tuple[float, float]) -> tuple[float, float]:
    """Smallest and largest value of fn(**values) when every argument varies over its rounding interval
    (a float) or a given (low, high) pair. Corner enumeration, exact for functions monotone in each
    argument, which every A3 check is over these small intervals (tests compare it with a dense grid)."""
    import itertools

    boxes = {k: (v if isinstance(v, tuple) else rounding_interval(v)) for k, v in values.items()}
    results = [fn(**dict(zip(boxes, corner))) for corner in itertools.product(*boxes.values())]
    return min(results), max(results)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------------------------
# A1: METR time-horizon doubling time
# ---------------------------------------------------------------------------------------------


def metr_points(sota_only: bool, max_minutes: float | None, since: dt.date | None) -> list[dict[str, Any]]:
    """Models from METR's file with release date and p50 horizon (minutes), filtered.

    State of the art follows METR's code (audit 2): a model is SOTA if its p50 is at least the highest
    p50 among the models METR measured that were released inside the window up to its release date;
    METR recomputes this after cutting the window (get_sota_agents in
    https://github.com/METR/eval-analysis-public, src/horizon/plot/bootstrap_ci.py). The 16-hour
    exclusion, stated in the data file's comment, is applied afterwards. For this file the result
    equals the file's all-time is_sota flag in the 2023-onward window.
    """
    data = load_yaml(METR_FILE)
    window = []
    for model, record in data["results"].items():
        release = record["release_date"]
        release = release if isinstance(release, dt.date) else dt.date.fromisoformat(str(release))
        if since is None or release >= since:
            window.append((release, model, record["metrics"]))
    window.sort(key=lambda w: (w[0], w[1]))
    best = -math.inf
    rows = []
    for release, model, metrics in window:
        p50 = float(metrics["p50_horizon_length"]["estimate"])
        is_sota = p50 >= best
        best = max(best, p50)
        if sota_only and not is_sota:
            continue
        if max_minutes is not None and p50 > max_minutes:
            continue
        p50_ci = metrics["p50_horizon_length"]
        rows.append({
            "model": model, "release": release.isoformat(), "t": decimal_year(release), "p50_minutes": p50,
            # METR's 95% interval for this model's p50, as a standard deviation of log2(p50), assuming the
            # interval is symmetric in log space (used only for the post hoc prediction z-scores).
            "log2_sd": (math.log2(p50_ci["ci_high"]) - math.log2(p50_ci["ci_low"])) / (2 * 1.959964),
        })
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
    # Is the 2024-onward window really faster than the 2023-onward window? (post hoc)
    base = metr_points(**configs["A1a_from_2023_sota_le16h"])
    t = np.array([r["t"] for r in base])
    y = np.log2([r["p50_minutes"] for r in base])
    late = t >= decimal_year(dt.date(2024, 1, 1))
    # (1) Paired bootstrap over the 2023-onward models, refitting both windows on each resample. It is
    # kept for the record, but audit 2 found it degenerate: a resample that draws none of the few
    # models released in 2023 makes both windows identical, so the difference is exactly zero in about
    # (1 - k/n)^n of resamples. Once that share exceeds the 2.5% tail, the interval's lower end is
    # zero by construction and the bootstrap cannot test the difference.
    rng = np.random.default_rng(SEED)
    diffs: list[float] = []
    identical = 0
    while len(diffs) < N_BOOT:
        idx = rng.integers(0, t.size, t.size)
        sub_idx = idx[late[idx]]
        if np.ptp(t[idx]) == 0 or sub_idx.size < 3 or np.ptp(t[sub_idx]) == 0:
            continue
        s_all = np.polyfit(t[idx], y[idx], 1)[0]
        s_late = np.polyfit(t[sub_idx], y[sub_idx], 1)[0]
        if s_all > 0 and s_late > 0:
            diffs.append(DAYS_PER_YEAR / s_all - DAYS_PER_YEAR / s_late)
            identical += bool(late[idx].all())
    lo, hi = percentile_ci(np.array(diffs), 0.95)
    share_identical = identical / len(diffs)
    # (2) Replacement: Chow's predictive-failure test of the 2023 models against the 2024-onward line,
    # plus each 2023 model's residual in units of its prediction error and METR's own measurement error.
    early = ~late
    chow = chow_predictive_test(t[late], y[late], t[early], y[early])
    sd = np.array([r["log2_sd"] for r in base])
    chow["models_tested"] = [r["model"] for r, e in zip(base, early) if e]
    chow["residual_doublings"] = [float(v) for v in y[early] - np.polyval(np.polyfit(t[late], y[late], 1), t[early])]
    chow["prediction_z_with_measurement_error"] = prediction_z(t[late], y[late], t[early], y[early], sd[early])
    chow["rejects_at_5pct"] = bool(chow["p_value"] < 0.05)
    window_difference = {
        "compared": "A1a (from 2023) minus A1c (from 2024) doubling time, days",
        "point": fits["A1a_from_2023_sota_le16h"]["doubling_days"] - fits["A1c_from_2024_sota_le16h"]["doubling_days"],
        "ci95": [lo, hi],
        "excludes_zero": bool(lo > 0 or hi < 0),
        "n_window_a": int(t.size),
        "n_only_in_window_a": int(early.sum()),
        "share_identical_windows": share_identical,
        "degenerate": bool(share_identical > 0.025),
        "chow": chow,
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


def epoch_rows(since: dt.date | None, until: dt.date | None, frontier_only: bool) -> list[dict[str, Any]]:
    """Notable models with a training-compute estimate, filtered by publication date (None: no bound)."""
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
            if (since and day < since) or (until and day > until) or compute <= 0:
                continue
            if frontier_only and row.get("Frontier model", "").strip().lower() not in ("true", "yes", "1"):
                continue
            rows.append({"model": row["Model"], "t": decimal_year(day), "compute": compute})
    return sorted(rows, key=lambda r: r["t"])


def running_top(rows: list[dict[str, Any]], k: int = 10, pool_same_date: bool = False) -> list[dict[str, Any]]:
    """Models that were among the k most compute-intensive released so far (a 'running top ten').

    With pool_same_date, models published on the same date are ranked together, against every model
    published on or before that date, as in Epoch's analysis notebook for the 2024 post
    (https://colab.research.google.com/drive/14VCKN6bmBjTXxQjww8bQa8aEf6A4azXK, linked from its
    footnote 3); otherwise models are added one at a time in date order.
    """
    ordered = sorted(rows, key=lambda r: r["t"])
    kept, seen = [], []
    if not pool_same_date:
        for r in ordered:
            seen.append(r["compute"])
            if r["compute"] >= sorted(seen, reverse=True)[:k][-1]:
                kept.append(r)
        return kept
    for day in sorted({r["t"] for r in ordered}):
        same = [r for r in ordered if r["t"] == day]
        seen += [r["compute"] for r in same]
        threshold = sorted(seen, reverse=True)[:k][-1]
        kept += [r for r in same if r["compute"] >= threshold]
    return kept


# Epoch's notebook drops these two as outliers before fitting the frontier trend (filter_alphago_outliers).
ALPHAGO_OUTLIERS = {"AlphaGo Master", "AlphaGo Zero"}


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
        "A2c_frontier_2010_to_today": dict(since=dt.date(2010, 1, 1), until=None, frontier_only=True),  # the CSV flag: Epoch's current top-five definition (https://epoch.ai/data/ai-models)
    }
    fits = {}
    for name, cfg in configs.items():
        rows = epoch_rows(**cfg)
        fits[name] = {"config": {k: (v.isoformat() if isinstance(v, dt.date) else v) for k, v in cfg.items()}, **growth_fit(rows)}
        log.info("%s: n=%d growth %.2fx/yr (90%% CI %.2f-%.2f)", name, len(rows), fits[name]["growth_per_year"], *fits[name]["growth_per_year_ci"])
    # Epoch's frontier definition: models "in the top 10 of training compute when they were released",
    # to the blog's date (post hoc).
    # A2d ranks only models from 2010 on, so the first models of the 2010s count as top ten trivially.
    top = running_top(epoch_rows(since=dt.date(2010, 1, 1), until=blog_date, frontier_only=False))
    fits["A2d_running_top10_2010_to_blog_date"] = {"config": {"since": "2010-01-01", "until": blog_date.isoformat(), "selection": "running top ten by training compute, ranked among models from 2010 on"}, **growth_fit(top)}
    # A2e (audit 2) follows Epoch's notebook: rank every model against all models published on or before
    # its date, including those before 2010, with same-date models ranked together; then keep models
    # after 2010-01-01 and drop AlphaGo Master and Zero as Epoch does.
    start = decimal_year(dt.date(2010, 1, 1))
    ranked = running_top(epoch_rows(since=None, until=blog_date, frontier_only=False), pool_same_date=True)
    top_full = [r for r in ranked if r["t"] > start and r["model"] not in ALPHAGO_OUTLIERS]
    fits["A2e_running_top10_full_history_2010_to_blog_date"] = {"config": {"since": "2010-01-01", "until": blog_date.isoformat(), "selection": "running top ten by training compute ranked among all earlier models, same-date models pooled, AlphaGo Master and Zero excluded (Epoch's notebook)"}, **growth_fit(top_full)}
    # Published values are read from the verified source entry, not typed here (review m28).
    from atlas.load import load_source

    stats = {k: v for law in load_source(ROOT / "data" / "sources" / "sevilla2024compute.yaml").laws for k, v in law.stats.items()}
    published = {"growth_per_year": stats["notable_x_per_year"].value, "ci90": list(stats["notable_x_per_year"].ci)}
    published_frontier = {"growth_per_year": stats["frontier_x_per_year"].value, "ci90": list(stats["frontier_x_per_year"].ci)}
    main = fits["A2a_notable_2010_to_blog_date"]
    within = published["ci90"][0] <= main["growth_per_year"] <= published["ci90"][1]
    def frontier_check(key: str, label: str) -> dict[str, Any]:
        """Post hoc: a running-top-ten fit vs Epoch's published frontier estimate, same criterion as A2a."""
        f = fits[key]
        lo, hi = published_frontier["ci90"]
        within = lo <= f["growth_per_year"] <= hi
        return {
            "compared": f"{label} vs Epoch's published frontier estimate",
            "our_growth": f["growth_per_year"],
            "our_ci90": f["growth_per_year_ci"],
            "within_published_ci": within,
            "intervals_overlap": bool(f["growth_per_year_ci"][0] <= hi and lo <= f["growth_per_year_ci"][1]),
            "verdict": "reproduced" if within else "not reproduced",
            "pre_registered": False,
        }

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
        "post_hoc": ["A2b_notable_2010_to_today", "A2c_frontier_2010_to_today", "A2d_running_top10_2010_to_blog_date", "A2e_running_top10_full_history_2010_to_blog_date"],
        # Audit 2: the comparison uses A2e, the literal reading of Epoch's definition (ranked among all
        # earlier models). A2d, which ranks only models from 2010 on, is kept as a sensitivity check.
        "frontier_comparison": frontier_check("A2e_running_top10_full_history_2010_to_blog_date", "A2e (running top ten among all earlier models, 2010 to the blog date)"),
        "frontier_comparison_2010_ranking": frontier_check("A2d_running_top10_2010_to_blog_date", "A2d (running top ten among models from 2010 on, to the blog date)"),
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
            # Audit 2: read as a perplexity, the floor E is the perplexity reached with infinite N and D;
            # a perplexity below one would mean a negative cross-entropy, which is impossible.
            "floor_below_one_as_perplexity": bool(perplexity and p["E"] < 1),
        }
    checks["chinchilla_form_corner_plausibility"] = corners
    # Llama 3: the printed (alpha, A) should reproduce the token count the paper states for its
    # extrapolation to the flagship budget (Sec. 3.2.1).
    llama = laws[("llama3-2024", "optimal-tokens")]
    stated = next(p for p in llama.points if "extrapolation" in p.label)
    checks["llama3_tokens_from_printed_constants"] = llama.params["k"].value * stated.x ** llama.params["a"].value
    checks["llama3_tokens_stated"] = stated.y
    checks.update(rounding_checks(val, consts, laws, chinchilla_c, params, tokens, llama, stated))
    checks["vocab_ceiling_tokens"] = VOCAB_CEILING
    out["reproduction"] = {"verdict": "computed", "note": "Values recomputed from curated constants; see tests/test_consistency.py for the assertions."}
    return out


def rounding_checks(val: Any, consts: Any, laws: dict, chinchilla_c: float, params: list, tokens: list, llama: Any, stated: Any) -> dict[str, Any]:
    """Audit 2: each A3 comparison evaluated over the rounding intervals of the printed values, as
    protocol section 5 requires ('within the rounding of the source'). A mismatch is reported only if
    the computed interval and the stated value's interval do not overlap."""
    out: dict[str, Any] = {}

    def overlap(a: tuple[float, float], b: tuple[float, float]) -> bool:
        return a[0] <= b[1] and b[0] <= a[1]

    def allocation_exponent(alpha: float, beta: float) -> float:
        return beta / (alpha + beta)

    # Chinchilla's a = beta/(alpha+beta): printed constants vs Table 2's printed a; unrounded constants
    # vs the a printed next to them in Besiroglu et al.'s Table 1.
    hoff, unr = consts("hoffmann2022", "parametric-loss"), consts("besiroglu2024", "hoffmann-unrounded")
    out["hoffmann_printed_a_interval"] = interval_range(allocation_exponent, alpha=hoff["alpha"], beta=hoff["beta"])
    out["hoffmann_table2_a_interval"] = rounding_interval(val("hoffmann2022", "approach3-a", "a"))
    out["hoffmann_printed_a_consistent_within_rounding"] = overlap(out["hoffmann_printed_a_interval"], out["hoffmann_table2_a_interval"])
    out["hoffmann_unrounded_a_interval"] = interval_range(allocation_exponent, alpha=unr["alpha"], beta=unr["beta"])
    out["besiroglu_printed_a_unrounded_interval"] = rounding_interval(val("besiroglu2024", "hoffmann-unrounded", "a_printed"))
    out["hoffmann_unrounded_a_consistent_within_rounding"] = overlap(out["hoffmann_unrounded_a_interval"], out["besiroglu_printed_a_unrounded_interval"])

    # Tokens per parameter at Gopher's budget, over the rounding of the printed constants, and the
    # budget at which the unrounded constants reach the ratio Besiroglu et al. state (they do not say
    # which budget they used). D/N = G^-2 (C/6)^(b - a) from Hoffmann et al. Eq. 4.
    def tokens_per_param(A: float, B: float, alpha: float, beta: float) -> float:
        n, d = chinchilla_optimum({"A": A, "B": B, "alpha": alpha, "beta": beta}, chinchilla_c)
        return d / n

    out["hoffmann_printed_tokens_per_param_interval"] = interval_range(tokens_per_param, **{k: hoff[k] for k in ("A", "B", "alpha", "beta")})
    stated_hoff = val("besiroglu2024", "hoffmann-unrounded", "tokens_per_param_stated")
    out["besiroglu_stated_tokens_per_param_hoffmann"] = stated_hoff
    out["besiroglu_stated_tokens_per_param_replication"] = val("besiroglu2024", "replication-fit", "tokens_per_param_stated")
    g = (unr["alpha"] * unr["A"] / (unr["beta"] * unr["B"])) ** (1 / (unr["alpha"] + unr["beta"]))
    b_minus_a = (unr["alpha"] - unr["beta"]) / (unr["alpha"] + unr["beta"])
    out["hoffmann_unrounded_budget_for_stated_ratio"] = 6 * (stated_hoff * g**2) ** (1 / b_minus_a)
    out["chinchilla_budget"] = chinchilla_c

    # Table 3 rows: C / 6ND over the rounding of C, N and D, against Table A4's printed range (itself
    # widened by its rounding); and the Gopher row at the paper's own FLOP count (App. F).
    a4 = (val("hoffmann2022", "flop-count", "ratio_ours_over_6nd_min"), val("hoffmann2022", "flop-count", "ratio_ours_over_6nd_max"))
    a4_box = (rounding_interval(a4[0])[0], rounding_interval(a4[1])[1])
    out["chinchilla_table_a4_range"] = list(a4)
    intervals = {p.label: interval_range(lambda C, N, D: C / (6 * N * D), C=p.x, N=p.y, D=t.y) for p, t in zip(params, tokens)}
    out["chinchilla_table3_c_over_6nd_interval"] = intervals
    out["chinchilla_table3_rows_below_a4_at_printed_values"] = [p.label for p, t in zip(params, tokens) if p.x / (6 * p.y * t.y) < a4[0]]
    out["chinchilla_table3_rows_outside_a4_beyond_rounding"] = [label for label, iv in intervals.items() if not overlap(iv, a4_box)]
    gopher = next((p, t) for p, t in zip(params, tokens) if p.x == chinchilla_c)
    out["chinchilla_gopher_flops_own_count"] = val("hoffmann2022", "flop-count", "gopher_flops_own_count")
    out["chinchilla_gopher_row_own_count_over_6nd"] = out["chinchilla_gopher_flops_own_count"] / (6 * gopher[0].y * gopher[1].y)

    # Llama 3: tokens from the printed (alpha, A) at the flagship budget, over their rounding.
    out["llama3_tokens_interval_from_printed_constants"] = interval_range(lambda k, a, C: k * C**a, k=llama.params["k"].value, a=llama.params["a"].value, C=stated.x)
    out["llama3_stated_tokens_interval"] = rounding_interval(stated.y)
    out["llama3_mismatch_beyond_rounding"] = not overlap(out["llama3_tokens_interval_from_printed_constants"], out["llama3_stated_tokens_interval"])

    # Jones: the slope printed with one decimal implies a range for the test-compute cut per decade.
    jones_slope = val("jones2021", "train-test", "a")
    out["jones_test_cut_interval_from_slope"] = interval_range(lambda a: 10 ** (-a), a=jones_slope)
    out["jones_consistent_within_rounding"] = overlap(out["jones_test_cut_interval_from_slope"], (val("jones2021", "train-test", "test_compute_cut_per_tenfold_train_x"),) * 2)

    # DeepSeek: M_opt * D_opt = C requires prefactors multiplying to one and exponents summing to one.
    out["deepseek_m_times_d_prefactor_interval"] = interval_range(lambda m, d: m * d, m=val("deepseek2024llm", "m-opt", "k"), d=val("deepseek2024llm", "d-opt", "k"))
    out["deepseek_m_plus_d_exponents_interval"] = interval_range(lambda m, d: m + d, m=val("deepseek2024llm", "m-opt", "a"), d=val("deepseek2024llm", "d-opt", "a"))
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


def _cached_texts(source: Any) -> list[str]:
    """Normalized cached text(s) a source was verified against, read from cache/ without any network
    access (same cache key as atlas.fetch.Fetcher); empty if the source was never fetched."""
    from atlas.textnorm import normalize

    v = f"v{source.arxiv_version}" if source.arxiv_version else ""
    key = f"arxiv:{source.arxiv_id}{v}" if source.arxiv_id else f"page:{source.url}"
    path = ROOT / "cache" / f"{hashlib.sha1(key.encode()).hexdigest()}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    texts = [normalize(data.get("text") or "", pdf=data.get("is_pdf", False))]
    if data.get("extra_text"):
        texts.append(normalize(data["extra_text"]))
    return texts


def run_verification_control() -> dict[str, Any]:
    """Negative control of the number matcher (audit 2, post hoc).

    A 'found' verdict means the value is written somewhere in the source text, not at its locator. To
    measure how much that discriminates, every constant with a 'found' or 'weak' verdict is perturbed
    by one unit in its last stored digit (0.34 -> 0.33 and 0.35; 406.4 -> 406.3 and 406.5), and the
    same matcher is asked whether the perturbed value is also written in the same cached text. The
    share of perturbed values that are 'found' estimates how often a one-digit transcription error
    would still pass verification.
    """
    from atlas.load import load_all
    from atlas.verify import _dataset_text, _needs_context, _value_written, checkable_items, item_key, load_verdicts

    verdicts = load_verdicts(RESULTS / "verification.json")
    tested = {"all": [0, 0], "common_numbers": [0, 0], "distinctive_numbers": [0, 0]}  # [perturbed found, perturbed tested]
    items_with_any = {"all": [0, 0], "common_numbers": [0, 0], "distinctive_numbers": [0, 0]}  # [items, items tested]
    skipped_no_text = 0
    for source in load_all().sources:
        texts = _cached_texts(source)
        for path, kind, payload in checkable_items(source):
            if kind != "param":
                continue
            record = verdicts.get(item_key(source.id, path, kind, payload))
            if not record or record["status"] not in ("found", "weak") or payload.value == 0:
                continue
            target = [_dataset_text(source, path)[1]] if payload.locator.kind == "dataset" else texts
            if not any(target):
                skipped_no_text += 1
                continue
            step = 10 ** (math.floor(math.log10(abs(payload.value))) - sig_digits(payload.value) + 1)
            hits = [_value_written(payload.value + d, target) for d in (-step, step)]
            group = "common_numbers" if _needs_context(payload.value) else "distinctive_numbers"
            for g in ("all", group):
                tested[g][0] += sum(hits)
                tested[g][1] += len(hits)
                items_with_any[g][0] += any(hits)
                items_with_any[g][1] += 1
    if not tested["all"][1]:
        raise RuntimeError("no cached source texts in cache/: run `uv run atlas verify` first (the control reads the texts offline)")
    share = {g: {"perturbed_found": f, "perturbed_tested": n, "share": f / n if n else None} for g, (f, n) in tested.items()}
    items = {g: {"items_with_a_found_perturbation": f, "items_tested": n, "share": f / n if n else None} for g, (f, n) in items_with_any.items()}
    return {
        "analysis": "verification negative control (audit 2, post hoc)",
        "method": "each constant with a found or weak verdict is shifted by one unit in its last stored digit, both ways; the matcher (atlas.verify._value_written) is run on the same cached text",
        "perturbations": share,
        "items": items,
        "skipped_no_cached_text": skipped_no_text,
        "reproduction": {"verdict": "computed", "note": "Common numbers are those atlas.verify._needs_context flags (whole numbers below 100, decimals with at most two significant digits)."},
    }


def run_audit2() -> dict[str, Any]:
    """Census of audit 2 (reports/reviews/audit-2/protocol.md): sources with at least one critical or
    major finding in their data file, counted from the findings files. Every item in the data files had
    a passing verification verdict when the audit started (CI requires it), so critical findings of
    category value or meaning are cases where 'found in the source' did not establish correctness."""
    import re

    folder = ROOT / "reports" / "reviews" / "audit-2"
    findings = [dict(f, batch=p.stem.removeprefix("findings-")) for p in sorted(folder.glob("findings-*.json")) for f in json.loads(p.read_text(encoding="utf-8"))]
    population = sorted(p.stem for p in (ROOT / "data" / "sources").glob("*.yaml"))

    def data_source(f: dict[str, Any]) -> str | None:
        m = re.search(r"data/sources/([\w-]+)\.yaml", str(f.get("file", "")).replace("\\", "/"))
        return m.group(1) if m else None

    def sources_with(severities: set[str]) -> list[str]:
        return sorted({s for f in findings if f.get("severity") in severities and (s := data_source(f)) in population})

    severe = sources_with({"critical", "major"})
    anything = sources_with({"critical", "major", "minor"})
    by = lambda key: dict(sorted(Counter(str(f.get(key, "")) for f in findings).items()))  # noqa: E731
    found_but_wrong = [f["id"] for f in findings if f.get("severity") == "critical" and data_source(f) and f.get("category") in ("value", "meaning")]
    return {
        "audit": "reports/reviews/audit-2/protocol.md",
        "population": len(population),
        "findings": len(findings),
        "by_severity": by("severity"),
        "by_status": by("status"),
        "by_category": by("category"),
        "by_batch": by("batch"),
        "sources_with_critical_or_major": {"sources": severe, "count": len(severe), "share": len(severe) / len(population)},
        "sources_with_any_finding": {"sources": anything, "count": len(anything), "share": len(anything) / len(population)},
        "critical_value_or_meaning_findings_on_verified_items": {"ids": found_but_wrong, "count": len(found_but_wrong)},
        "reproduction": {"verdict": "computed", "note": "A census of all sources by an AI auditor; a lower bound on the true error count, since the auditor's recall is below one."},
    }


def run(analysis: str) -> int:
    """Run A1, A2, A3 or all and write results/*.json; returns a process exit code."""
    RESULTS.mkdir(exist_ok=True)
    jobs = {
        "metr": ("a1_metr.json", run_metr),
        "epoch": ("a2_epoch.json", run_epoch),
        "consistency": ("a3_consistency.json", run_consistency),
        "review": ("r1_review.json", run_review),
        "control": ("verification_control.json", run_verification_control),
        "audit2": ("audit2_review.json", run_audit2),
    }
    for key in jobs if analysis == "all" else [analysis]:
        filename, fn = jobs[key]
        result = fn()
        (RESULTS / filename).write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        log.info("wrote results/%s: %s", filename, result["reproduction"]["verdict"])
    return 0
