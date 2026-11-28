"""Analysis A3 (pre-registered): extracted constants must reproduce each source's own derived claims.

Global context: reports/preregistration.md §6. A transcription error in a constant usually breaks a
relationship the source itself states (e.g. an allocation exponent derived from the loss fit). The
quantities are computed by atlas.derive.run_consistency (also written to results/a3_consistency.json
for the report); each test compares them with values stated in the sources, which are themselves
stored and verified in data/sources/. Tolerances equal the rounding of the claim in the source.
Documented findings (mismatches inside the sources) are asserted as such, not hidden.
"""

import pytest

from atlas.derive import run_consistency


@pytest.fixture(scope="module")
def c():
    return run_consistency()["checks"]


def test_chinchilla_approach3_exponent_from_printed_constants(c):
    """Hoffmann et al. Eq. 4: a = beta/(alpha+beta); Table 2 prints a = 0.46 (two decimals)."""
    assert c["hoffmann_printed_a_from_constants"] == pytest.approx(c["hoffmann_table2_a_approach3"], abs=0.01)


def test_unrounded_constants_vs_printed_exponent_finding(c):
    """Finding: with the unrounded constants beta/(alpha+beta) differs from the printed a (Besiroglu et
    al. Table 1, which matches Hoffmann et al.'s interval) by more than the third-decimal rounding."""
    assert abs(c["hoffmann_unrounded_a_from_constants"] - c["besiroglu_printed_a_unrounded"]) > 0.002


def test_replication_allocation_exponent(c):
    """Besiroglu et al. Table 1 prints a = beta/(alpha+beta) for the refit to four decimals."""
    assert c["besiroglu_replication_a_from_constants"] == pytest.approx(c["besiroglu_printed_a_replication"], abs=0.00005)


def test_replication_implies_about_twenty_tokens_per_parameter(c):
    """Besiroglu et al.: 'our fitted model implies an optimal ratio of around 20 tokens per parameter'."""
    assert 15 <= c["besiroglu_replication_tokens_per_param_at_chinchilla_budget"] <= 30


def test_original_fit_implies_far_more_tokens_per_parameter(c):
    """Besiroglu et al.: Hoffmann et al.'s parameters suggest 'approximately 70 tokens per parameter'.
    Finding: with the unrounded constants the ratio is near that; with the printed ones it is higher."""
    assert 50 <= c["hoffmann_unrounded_tokens_per_param_at_chinchilla_budget"] <= 90
    assert c["hoffmann_printed_tokens_per_param_at_chinchilla_budget"] > c["hoffmann_unrounded_tokens_per_param_at_chinchilla_budget"]


def test_chinchilla_table3_obeys_six_nd(c):
    """Table 3 FLOPs vs C = 6ND. The paper's FLOP count differs from 6ND by factors of 0.99 to 1.10
    (Table A4), so each row must fall in that range. Finding: one row (67B) deviates by about 5%."""
    ratios = c["chinchilla_table3_6nd_over_c"]
    assert all(0.99 <= r <= 1.10 for r in ratios.values())
    assert [label for label, r in ratios.items() if abs(r - 1) >= 0.01] == ["67B"]


def test_scalerl_window_sensitivity_within_stated_margin(c):
    """App. A.7: asymptotes from different fit windows stay within the stated error margin."""
    assert c["scalerl_asymptote_spread_across_windows"] <= c["scalerl_stated_error_margin"] + 1e-9


def test_scalerl_sigmoid_reaches_half_gain_at_midpoint():
    """Eq. 1: at C = C_mid the reward gain is half of the asymptotic gain (A - R0)."""
    from atlas.load import load_all

    atlas = load_all()
    law = next(l for s in atlas.sources if s.id == "khatri2025scalerl" for l in s.laws if l.id == "scalerl")
    values = {k: law.params[k].value for k in ("A", "B", "C_mid")} | {"R_0": 0.0, "C": law.params["C_mid"].value}
    assert atlas.forms["sigmoid_saturating"].evaluate(values) == pytest.approx(law.params["A"].value / 2)


def test_chinchilla_form_corner_plausibility_finding(c):
    """Finding: evaluated in raw counts at the largest fitted N and D, Chinchilla's reducible loss is a
    fraction of E, while four of Aghajanyan et al.'s uni-modal fits (text, code, image, image-text)
    give a reducible loss several times E, i.e. constants that cannot reproduce measured losses as
    printed (the paper does not state units). Flagged in the source's caveats."""
    corners = c["chinchilla_form_corner_plausibility"]
    assert corners["hoffmann2022/parametric-loss"]["ratio_to_E"] < 1
    assert corners["besiroglu2024/replication-fit"]["ratio_to_E"] < 1
    implausible = {law for law, v in corners.items() if v["ratio_to_E"] > 1}
    assert implausible == {f"aghajanyan2023/{m}" for m in ("text", "code", "image", "image-text")}


def test_llama3_printed_constants_vs_stated_extrapolation_finding(c):
    """Finding: Llama 3's printed (alpha, A) = (0.53, 0.29) give far fewer tokens at the flagship budget
    than the 16.55T the paper states for its extrapolation (Sec. 3.2.1); the printed constants are
    rounded or refer to a different unit, so they cannot reproduce the paper's own prediction."""
    ratio = c["llama3_tokens_stated"] / c["llama3_tokens_from_printed_constants"]
    assert ratio > 1.3


def test_o1_last_test_time_point_matches_reported_pass1(c):
    """The highest digitized test-time point of the o1 chart matches the reported pass@1 within reading error."""
    assert c["o1_highest_test_time_point_percent"] == pytest.approx(c["o1_reported_pass1_percent"], abs=1.5)
