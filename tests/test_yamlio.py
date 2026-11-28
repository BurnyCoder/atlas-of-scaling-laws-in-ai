"""Tests for YAML 1.2 float loading (atlas.yamlio): 8.8e13 must load as a float, not a string."""

from atlas.yamlio import loads_yaml


def test_scientific_notation_without_sign_is_float():
    data = loads_yaml("a: 8.8e13\nb: 1e9\nc: -2.5E-3\nd: 2542\ne: 0.076\nf: '8.8e13'\ng: 2024-06-20\n")
    assert data["a"] == 8.8e13 and isinstance(data["a"], float)
    assert data["b"] == 1e9 and isinstance(data["b"], float)
    assert data["c"] == -2.5e-3
    assert data["d"] == 2542 and isinstance(data["d"], int)
    assert data["e"] == 0.076
    assert data["f"] == "8.8e13"  # quoted stays a string
    assert str(data["g"]) == "2024-06-20"  # dates still resolve as dates
