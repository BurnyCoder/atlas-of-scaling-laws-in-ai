"""Tests for the functional-form registry (atlas.forms).

Global context: data/forms.yaml is the single definition of every law's equation. These tests
check that each form parses with an explicit symbol table, that the generated TypeScript and LaTeX
come from that same expression, and, independently of sympy, that key forms evaluate to values
computed by hand with the math module.
"""

import math
from pathlib import Path

import pytest

from atlas.forms import load_forms, generate_ts, golden_values

FORMS_PATH = Path(__file__).resolve().parents[1] / "data" / "forms.yaml"


@pytest.fixture(scope="module")
def forms():
    return load_forms(FORMS_PATH)


def test_every_form_declares_its_symbols(forms):
    for form in forms.values():
        free = {s.name for s in form.expr.free_symbols}
        assert free == set(form.inputs) | set(form.params), form.id


def test_every_exponent_has_a_declared_kind(forms):
    """Review C3: the exponent atlas groups exponents by a declared kind, never by guessing.
    A loss-decay exponent must not be shown as a growth exponent."""
    from atlas.forms import EXPONENT_KINDS

    for form in forms.values():
        if form.exponents:
            assert form.exponent_kind in EXPONENT_KINDS, form.id
    assert forms["chinchilla"].exponent_kind == "decay_reducible"
    assert forms["kaplan_nd"].exponent_kind == "decay_total"
    assert forms["power_law_scale"].exponent_kind == "growth"


def test_E_is_a_symbol_not_eulers_number(forms):
    # In plain sympy, "E" parses as Euler's number; the registry must treat it as a constant.
    chinchilla = forms["chinchilla"]
    assert "E" in {s.name for s in chinchilla.expr.free_symbols}


def test_chinchilla_matches_hand_computation(forms):
    v = {"N": 7.0e10, "D": 1.4e12, "E": 1.69, "A": 406.4, "B": 410.7, "alpha": 0.34, "beta": 0.28}
    expected = 1.69 + 406.4 / 7.0e10**0.34 + 410.7 / 1.4e12**0.28
    assert forms["chinchilla"].evaluate(v) == pytest.approx(expected, rel=1e-12)


def test_sigmoid_matches_hand_computation(forms):
    v = {"C": 5000.0, "R_0": 0.0, "A": 0.61, "B": 1.92, "C_mid": 2542.0}
    expected = 0.0 + (0.61 - 0.0) / (1 + (2542.0 / 5000.0) ** 1.92)
    assert forms["sigmoid_saturating"].evaluate(v) == pytest.approx(expected, rel=1e-12)
    # At the midpoint compute the curve is exactly halfway between R_0 and A.
    v["C"] = 2542.0
    assert forms["sigmoid_saturating"].evaluate(v) == pytest.approx(0.305, rel=1e-12)


def test_doubling_time_matches_hand_computation(forms):
    v = {"t": 2026.5, "y_0": 1.0, "t_0": 2024.0, "T_d": 0.5}
    assert forms["exponential_doubling"].evaluate(v) == pytest.approx(2 ** 5, rel=1e-12)


def test_latex_keeps_written_order(forms):
    assert forms["chinchilla"].latex == r"E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}"


def test_generated_ts_contains_every_form(forms):
    ts = generate_ts(forms)
    assert ts.startswith("// AUTO-GENERATED")
    for form_id in forms:
        assert f"{form_id}: {{" in ts
    assert "Math.pow(N, -alpha)" in ts


def test_golden_values_are_finite(forms):
    golden = golden_values(forms)
    assert set(golden) == set(forms)
    assert all(math.isfinite(g["value"]) for g in golden.values())
