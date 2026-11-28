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
        "reproduction": {
            "compared": "A1a vs METR from_2023_on",
            "our_days": main["doubling_days"],
            "metr_days": ref["point_estimate"],
            "metr_ci_days": [ref["ci_low"], ref["ci_high"]],
            "within_metr_ci": within,
            "verdict": "reproduced" if within else "not reproduced (method difference, see notes)",
            "note": "METR bootstraps hierarchically over tasks and runs; this refit bootstraps over models using only per-model estimates.",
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
    main = fits["A2a_notable_2010_to_blog_date"]
    published = {"growth_per_year": 4.1, "ci90": [3.7, 4.6]}
    within = published["ci90"][0] <= main["growth_per_year"] <= published["ci90"][1]
    return {
        "analysis": "A2",
        "question": "Can Epoch AI's 4.1x/year growth of notable-model training compute be reproduced from its released CSV?",
        "data_file": str(EPOCH_FILE.relative_to(ROOT).as_posix()),
        "data_sha256": sha256(EPOCH_FILE),
        "method": "OLS of log10(training FLOP) on publication date (decimal years); bootstrap over models, 10,000 resamples, seed 20261128, 90% percentile interval",
        "published": published,
        "published_source": "https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year",
        "fits": fits,
        "reproduction": {
            "compared": "A2a vs published 4.1x/year (90% CI 3.7-4.6)",
            "our_growth": main["growth_per_year"],
            "within_published_ci": within,
            "verdict": "reproduced" if within else "not reproduced (data revisions or filter differences, see notes)",
            "note": "Epoch's published fit used its dataset as of 2024 and its own notability and confidence filters; the CSV has been revised since.",
        },
    }


def run(analysis: str) -> int:
    """Run A1, A2 or both and write results/*.json; returns a process exit code."""
    RESULTS.mkdir(exist_ok=True)
    jobs = {"metr": ("a1_metr.json", run_metr), "epoch": ("a2_epoch.json", run_epoch)}
    for key in jobs if analysis == "all" else [analysis]:
        filename, fn = jobs[key]
        result = fn()
        (RESULTS / filename).write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        log.info("wrote results/%s: %s", filename, result["reproduction"]["verdict"])
    return 0
