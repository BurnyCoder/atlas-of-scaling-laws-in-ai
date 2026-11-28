"""Tests for the pre-registered reproductions (atlas.derive) on synthetic data with known answers.

Global context: A1 (METR doubling time) and A2 (Epoch compute growth) fit a straight line to the log
of a quantity against calendar time and bootstrap over data points (reports/preregistration.md §6).
These tests check that the estimator recovers a known growth rate and that the interval covers it.
"""

import numpy as np
import pytest

from atlas.derive import bootstrap_slopes, ols_slope, percentile_ci


def test_ols_recovers_known_slope():
    t = np.linspace(2019, 2026, 30)
    y = 0.75 * t + 3.0  # log2(horizon) rising 0.75 doublings per year
    slope, intercept = ols_slope(t, y)
    assert slope == pytest.approx(0.75)
    assert intercept == pytest.approx(3.0)


def test_bootstrap_interval_covers_truth_with_noise():
    rng = np.random.default_rng(0)
    t = np.sort(rng.uniform(2019, 2026, 40))
    y = 0.75 * t + rng.normal(0, 0.4, t.size)
    slopes = bootstrap_slopes(t, y, n=2000, seed=1)
    lo, hi = percentile_ci(slopes, 0.95)
    assert lo < 0.75 < hi
    assert hi - lo < 0.3


def test_bootstrap_is_reproducible_with_seed():
    t = np.arange(10.0)
    y = 2 * t + np.sin(t)
    a = bootstrap_slopes(t, y, n=200, seed=42)
    b = bootstrap_slopes(t, y, n=200, seed=42)
    assert np.array_equal(a, b)


def test_wilson_interval_matches_review_table():
    """The review reports 5/34 sources with a critical or major error, 95% Wilson CI 6.4%-30.1%."""
    from atlas.derive import wilson_ci

    lo, hi = wilson_ci(5, 34)
    assert (round(100 * lo, 1), round(100 * hi, 1)) == (6.4, 30.1)


def test_review_error_rate_counts_only_sampled_sources():
    from atlas.derive import run_review

    r = run_review()
    assert r["sample_size"] == 34
    assert set(r["critical_or_major"]["sources"]) <= set(r["any_severity"]["sources"])
    assert "krajewski2024" in r["critical_or_major"]["sources"]
