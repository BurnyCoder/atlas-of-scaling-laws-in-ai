"""Analysis A3 (pre-registered): extracted constants must reproduce each source's own derived claims.

Global context: reports/preregistration.md §6. A transcription error in a constant usually breaks a
relationship the source itself states (e.g. an allocation exponent derived from the loss fit). The
quantities are computed by atlas.derive.run_consistency (also written to results/a3_consistency.json
for the report); each test compares them with values stated in the sources, which are themselves
stored and verified in data/sources/. Protocol §5 asks for agreement "within the rounding of the
source": since audit 2, each comparison is made between rounding intervals (atlas.derive.rounding_checks),
and a mismatch is a finding only if the intervals do not overlap. Where a source gives no precision
("approximately", "around"), the tolerance is the curator's and is stated in the test (deviation D4).
Documented findings (mismatches inside the sources) are asserted as such, not hidden.
"""

import pytest

from atlas.derive import run_consistency


@pytest.fixture(scope="module")
def c():
    return run_consistency()["checks"]


def test_chinchilla_approach3_exponent_from_printed_constants(c):
    """Hoffmann et al. Eq. 4: a = beta/(alpha+beta). Over the rounding of the printed alpha and beta,
    the computed a overlaps Table 2's printed a, so the printed constants are consistent with it."""
    assert c["hoffmann_printed_a_consistent_within_rounding"]


def test_unrounded_constants_vs_printed_exponent_finding(c):
    """Finding (known, Besiroglu et al.): with the unrounded constants, beta/(alpha+beta) does not
    overlap the a printed next to them in Besiroglu et al.'s Table 1, even allowing for rounding."""
    assert not c["hoffmann_unrounded_a_consistent_within_rounding"]


def test_replication_allocation_exponent(c):
    """Besiroglu et al. Table 1 prints a = beta/(alpha+beta) for the refit to four decimals."""
    assert c["besiroglu_replication_a_from_constants"] == pytest.approx(c["besiroglu_printed_a_replication"], abs=0.00005)


def test_replication_implies_about_twenty_tokens_per_parameter(c):
    """Besiroglu et al.: their refit 'implies an optimal ratio of around 20 tokens per parameter'.
    'Around' gives no precision; curator tolerance: within a factor of 1.5 of the stated ratio."""
    stated = c["besiroglu_stated_tokens_per_param_replication"]
    assert stated / 1.5 <= c["besiroglu_replication_tokens_per_param_at_chinchilla_budget"] <= stated * 1.5


def test_original_fit_tokens_per_parameter_vs_stated(c):
    """Besiroglu et al.: Hoffmann et al.'s parameters suggest 'approximately 70 tokens per parameter',
    without stating the budget. At Gopher's budget the stated ratio lies inside the rounding range of
    the printed constants; the unrounded constants give less there and reach the stated ratio only at a
    larger budget (the ratio grows with compute because b > a)."""
    lo, hi = c["hoffmann_printed_tokens_per_param_interval"]
    stated = c["besiroglu_stated_tokens_per_param_hoffmann"]
    assert lo <= stated <= hi
    assert c["hoffmann_unrounded_tokens_per_param_at_chinchilla_budget"] < stated
    assert c["hoffmann_unrounded_budget_for_stated_ratio"] > c["chinchilla_budget"]


def test_chinchilla_table3_against_six_nd(c):
    """Table 3 FLOPs over 6ND, against Table A4's printed range of the paper's FLOP count over 6ND.
    Finding: at the printed values only the Gopher-budget row (67B) lies below the range, but within
    the rounding of its printed N and D it reaches the range, so it is not a mismatch beyond rounding.
    At the paper's own FLOP count of the Gopher run (App. F) the row lies inside the range."""
    assert c["chinchilla_table3_rows_below_a4_at_printed_values"] == ["67B"]
    assert c["chinchilla_table3_rows_outside_a4_beyond_rounding"] == []
    lo, hi = c["chinchilla_table_a4_range"]
    assert lo <= c["chinchilla_gopher_row_own_count_over_6nd"] <= hi


def test_deepseek_allocation_multiplies_back_to_compute(c):
    """Pre-registered: DeepSeek LLM Eq. 4, M_opt * D_opt = C, so the prefactors multiply to one and the
    exponents sum to one, within the rounding of the printed constants."""
    lo, hi = c["deepseek_m_times_d_prefactor_interval"]
    assert lo <= 1.0 <= hi
    lo, hi = c["deepseek_m_plus_d_exponents_interval"]
    assert lo <= 1.0 <= hi


def test_jones_slope_matches_stated_trade_off(c):
    """Pre-registered: Jones 2021 Fig. 9's slope, printed with one decimal, implies a range of the
    test-compute cut per tenfold training compute that contains the stated 'about 15x'."""
    assert c["jones_consistent_within_rounding"]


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
    """Finding: read directly as losses, two of Aghajanyan et al.'s printed fits (image, image-text)
    give, at the largest fitted N and D, a loss above a uniform guess over the ceiling vocabulary even
    in bits. Read as perplexities (the atlas's reading of their Eq. 3), every fit is plausible at that
    corner, but the code fit's floor E is below one, an impossible perplexity, so neither reading fits
    every printed fit. Chinchilla, its replication and Krajewski et al.'s dense baseline are plausible."""
    corners = c["chinchilla_form_corner_plausibility"]
    assert not {law for law, v in corners.items() if v["implausible"]}
    as_loss = {law for law, v in corners.items() if v["implausible_if_read_as_loss"]}
    assert {"aghajanyan2023/image", "aghajanyan2023/image-text"} <= as_loss
    assert all(law.startswith("aghajanyan2023/") for law in as_loss)
    assert {law for law, v in corners.items() if v["floor_below_one_as_perplexity"]} == {"aghajanyan2023/code"}
    for law in ("hoffmann2022/parametric-loss", "besiroglu2024/replication-fit", "krajewski2024/dense"):
        assert corners[law]["drawn_as"] == "loss" and not corners[law]["implausible_if_read_as_loss"], law


def test_llama3_printed_constants_vs_stated_extrapolation_finding(c):
    """Finding: Llama 3's printed (alpha, A) give fewer tokens at the flagship budget than the
    extrapolation the paper states (Sec. 3.2.1), even at the most favourable corner of their rounding,
    so rounding of the printed digits cannot explain the gap."""
    assert c["llama3_mismatch_beyond_rounding"]
    assert c["llama3_tokens_interval_from_printed_constants"][1] < c["llama3_stated_tokens_interval"][0]


def test_o1_last_test_time_point_matches_reported_pass1(c):
    """The highest digitized test-time point of the o1 chart matches the reported pass@1 within reading
    error (curator tolerance of one and a half percentage points)."""
    assert c["o1_highest_test_time_point_percent"] == pytest.approx(c["o1_reported_pass1_percent"], abs=1.5)
