"""Analysis A3 (pre-registered): extracted constants must reproduce each source's own derived claims.

Global context: reports/preregistration.md §6. A transcription error in a constant usually breaks
a relationship the source itself states (e.g. an allocation exponent derived from the loss fit).
Each test cites the claim it checks. Tolerances equal the rounding of the claim in the source.
"""

import pytest

from atlas.load import load_all


@pytest.fixture(scope="module")
def laws():
    atlas = load_all()
    return {(s.id, law.id): law for s in atlas.sources for law in s.laws}


def p(law, name):
    """Value of a constant or reported statistic."""
    return (law.params.get(name) or law.stats[name]).value


def chinchilla_optimum(E, A, B, alpha, beta, C):
    """Compute-optimal (N, D) of L = E + A/N^alpha + B/D^beta under C = 6ND (Hoffmann et al. Eq. 4)."""
    G = (alpha * A / (beta * B)) ** (1 / (alpha + beta))
    a, b = beta / (alpha + beta), alpha / (alpha + beta)
    return G * (C / 6) ** a, (C / 6) ** b / G


def test_chinchilla_approach3_exponent_from_loss_fit(laws):
    """Hoffmann et al. Eq. 4 gives a = beta/(alpha+beta); Table 2 reports a = 0.46 for Approach 3."""
    fit = laws[("hoffmann2022", "parametric-loss")]
    a = p(fit, "beta") / (p(fit, "alpha") + p(fit, "beta"))
    # Printed (rounded) constants give 0.4516; the paper's 0.46 comes from unrounded constants.
    assert a == pytest.approx(p(laws[("hoffmann2022", "approach3-a")], "a"), abs=0.01)


def test_unrounded_chinchilla_constants_vs_printed_exponent(laws):
    """Finding (A3): beta/(alpha+beta) from the unrounded constants is 0.4565, while the value printed
    next to them in Besiroglu et al. Table 1 (and the interval in Hoffmann et al. Table 2) is 0.454.
    The mismatch is small but beyond rounding; it is reported, not corrected
    (reports/experiments/a3-consistency/experiment.md)."""
    fit = laws[("besiroglu2024", "hoffmann-unrounded")]
    a = p(fit, "beta") / (p(fit, "alpha") + p(fit, "beta"))
    assert a == pytest.approx(0.4565, abs=0.0005)
    assert abs(a - 0.454) > 0.002


def test_replication_allocation_exponent(laws):
    """Besiroglu et al. Table 1 reports a = beta/(alpha+beta) = 0.5126 for their refit."""
    fit = laws[("besiroglu2024", "replication-fit")]
    assert p(fit, "beta") / (p(fit, "alpha") + p(fit, "beta")) == pytest.approx(0.5126, abs=0.0005)


def test_replication_implies_about_twenty_tokens_per_parameter(laws):
    """Besiroglu et al.: 'our fitted model implies an optimal ratio of around 20 tokens per parameter'."""
    fit = laws[("besiroglu2024", "replication-fit")]
    n, d = chinchilla_optimum(*(p(fit, k) for k in ("E", "A", "B", "alpha", "beta")), C=5.76e23)
    assert 15 <= d / n <= 30


def test_original_fit_implies_far_more_tokens_per_parameter(laws):
    """Besiroglu et al.: Hoffmann et al.'s parameters suggest 'approximately 70 tokens per parameter'."""
    fit = laws[("besiroglu2024", "hoffmann-unrounded")]
    n, d = chinchilla_optimum(*(p(fit, k) for k in ("E", "A", "B", "alpha", "beta")), C=5.76e23)
    assert 50 <= d / n <= 90


def test_chinchilla_table3_obeys_six_nd(laws):
    """Table 3 FLOPs vs C = 6ND. The paper's FLOP count differs from 6ND by a factor of 0.99 to 1.10
    (Table A4), so each row must fall in that range. Finding (A3): eight rows agree within 1%; the
    67B row deviates by about 5% (5.76e23 / (6 x 67e9) = 1.43T tokens, printed as 1.5 Trillion)."""
    params = laws[("hoffmann2022", "approach1-params")].points
    tokens = laws[("hoffmann2022", "approach1-tokens")].points
    ratios = {}
    for pn, pt in zip(params, tokens):
        assert pn.x == pt.x
        ratios[pn.label] = 6 * pn.y * pt.y / pn.x
        assert 0.99 <= ratios[pn.label] <= 1.10, pn.label
    assert sum(abs(r - 1) < 0.01 for r in ratios.values()) == 8
    assert ratios["67B"] == pytest.approx(1.047, abs=0.002)


def test_scalerl_sigmoid_reaches_half_gain_at_midpoint(laws):
    """Eq. 1: at C = C_mid the reward gain is half of the asymptotic gain (A - R0)."""
    from atlas.forms import load_forms
    from atlas.load import DATA

    sigmoid = load_forms(DATA / "forms.yaml")["sigmoid_saturating"]
    law = laws[("khatri2025scalerl", "scalerl")]
    values = {k: p(law, k) for k in ("A", "B", "C_mid")} | {"R_0": 0.0, "C": p(law, "C_mid")}
    assert sigmoid.evaluate(values) == pytest.approx(p(law, "A") / 2)


def test_scalerl_window_sensitivity_within_stated_margin(laws):
    """App. A.7: asymptotes from different fit windows stay within the stated error margin."""
    s = laws[("khatri2025scalerl", "fit-window-sensitivity")]
    asymptotes = [p(s, k) for k in ("A_window_1p5k_50k", "A_window_0_100k", "A_window_5k_50k")]
    assert max(asymptotes) - min(asymptotes) <= p(s, "A_error_margin") + 1e-9


def test_o1_last_test_time_point_matches_reported_pass1(laws):
    """The highest test-time point of the o1 chart should match the reported pass@1 (74%) within reading error."""
    from atlas.datasets import EXTRACTORS
    from atlas.load import ROOT

    law = laws[("openai2024o1", "test-time")]
    points = EXTRACTORS[law.dataset.extractor](ROOT / law.dataset.file, dict(law.dataset.options))
    reported = p(laws[("openai2024o1", "aime-sampling")], "pass1_percent")
    assert max(pt.y for pt in points) == pytest.approx(reported, abs=1.5)
