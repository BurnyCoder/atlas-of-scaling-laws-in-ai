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


def test_chow_predictive_test_accepts_points_on_the_line_and_rejects_far_ones():
    """Chow's (1960) predictive-failure test: extra points from the same line give a large p-value,
    points far off it a tiny one."""
    from atlas.derive import chow_predictive_test

    rng = np.random.default_rng(3)
    t = np.linspace(2024, 2026, 12)
    y = 2.0 * t + rng.normal(0, 0.3, t.size)
    t_new = np.array([2023.2, 2023.8])
    on_line = chow_predictive_test(t, y, t_new, 2.0 * t_new)
    off_line = chow_predictive_test(t, y, t_new, 2.0 * t_new + 3.0)
    assert on_line["p_value"] > 0.05
    assert off_line["p_value"] < 1e-3
    assert on_line["df"] == [2, 10]


def test_chow_statistic_matches_its_definition():
    """F = ((RSS_pooled - RSS_fit) / n_new) / (RSS_fit / (n_fit - 2)), computed by hand."""
    from atlas.derive import chow_predictive_test

    t = np.array([0.0, 1, 2, 3, 4, 5])
    y = np.array([0.1, 0.9, 2.2, 2.8, 4.1, 5.0])
    t_new, y_new = np.array([-1.0]), np.array([0.5])

    def rss(x, v):
        c = np.polyfit(x, v, 1)
        return float(((v - np.polyval(c, x)) ** 2).sum())

    expected = ((rss(np.r_[t, t_new], np.r_[y, y_new]) - rss(t, y)) / 1) / (rss(t, y) / 4)
    assert chow_predictive_test(t, y, t_new, y_new)["F"] == pytest.approx(expected)


def test_a1_window_bootstrap_degeneracy_is_reported():
    """The paired bootstrap of nested windows draws no 2023 model in about (1 - k/n)^n of resamples, so
    both windows coincide there and the interval's lower end is exactly zero by construction."""
    from atlas.derive import run_metr

    w = run_metr()["window_difference"]
    n, k = w["n_window_a"], w["n_only_in_window_a"]
    assert w["share_identical_windows"] == pytest.approx((1 - k / n) ** n, abs=0.01)
    assert w["degenerate"] is (w["share_identical_windows"] > 0.025)
    assert w["chow"]["df"] == [k, n - k - 2]


def test_rounding_interval_from_stored_digits():
    """Half a unit in the last printed digit; trailing zeros are not recoverable, so 8.0 counts as 8."""
    from atlas.derive import rounding_interval, sig_digits

    assert sig_digits(0.53) == 2 and sig_digits(1.655e13) == 4 and sig_digits(6.7e10) == 2 and sig_digits(8.0) == 1
    lo, hi = rounding_interval(0.53)
    assert (lo, hi) == pytest.approx((0.525, 0.535))
    lo, hi = rounding_interval(1.5e12)
    assert (lo, hi) == pytest.approx((1.45e12, 1.55e12))


def test_interval_range_by_corners_matches_a_dense_grid():
    """Corner enumeration equals a dense grid for a function monotone in each argument."""
    import itertools

    from atlas.derive import interval_range

    def f(a, k, c):
        return k * c**a

    lo, hi = interval_range(f, a=0.53, k=0.29, c=3.8e25)
    grid = [f(a, k, c) for a, k, c in itertools.product(np.linspace(0.525, 0.535, 5), np.linspace(0.285, 0.295, 5), np.linspace(3.75e25, 3.85e25, 5))]
    assert lo == pytest.approx(min(grid)) and hi == pytest.approx(max(grid))


def test_verification_negative_control_on_cached_texts():
    """Audit 2's negative control: shifting a constant by one unit in its last digit is 'found' more
    often for common numbers than for distinctive ones. Needs cache/ (gitignored), so CI skips it."""
    from atlas.derive import run_verification_control
    from atlas.load import ROOT

    if not any((ROOT / "cache").glob("*.json")):
        pytest.skip("no cached source texts (run `uv run atlas verify` first)")
    r = run_verification_control()["perturbations"]
    assert r["all"]["perturbed_tested"] > 0
    assert r["common_numbers"]["share"] > r["distinctive_numbers"]["share"]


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
