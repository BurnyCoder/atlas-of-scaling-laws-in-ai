"""Tests for source validation (atlas.load) and curation policy (atlas.policy).

Global context: the protocol (reports/preregistration.md §4) requires that constants match their
form, cross-references resolve, quotes respect license-dependent word limits, and explanatory
prose carries no hand-typed numbers (numbers enter only via {{law.param}} templates).
"""

import pytest
from pydantic import ValidationError

from atlas.load import cross_errors
from atlas.policy import prose_errors, quote_errors, resolve_templates
from atlas.schema import Source


def test_valid_source_passes(make_source, forms):
    src = Source.model_validate(make_source())
    assert cross_errors([src], forms) == []
    assert quote_errors(src) == []
    assert prose_errors(src, names=[]) == []


def test_unknown_field_is_rejected(make_source):
    data = make_source()
    data["titel"] = "typo"
    with pytest.raises(ValidationError):
        Source.model_validate(data)


def test_params_must_match_form(make_source, forms):
    data = make_source()
    del data["laws"][0]["params"]["beta"]
    errors = cross_errors([Source.model_validate(data)], forms)
    assert any("beta" in e for e in errors)


def test_inputs_must_cover_form_inputs(make_source, forms):
    data = make_source()
    data["laws"][0]["other_inputs"] = {}
    errors = cross_errors([Source.model_validate(data)], forms)
    assert any("inputs" in e for e in errors)


def test_unknown_cross_reference(make_source, forms):
    data = make_source()
    data["disputes"] = [{"id": "nonexistent2099", "note": "Disagrees."}]
    errors = cross_errors([Source.model_validate(data)], forms)
    assert any("nonexistent2099" in e for e in errors)


def test_quote_word_limit_depends_on_license(make_source):
    data = make_source()
    data["quotes"][0]["text"] = " ".join(["word"] * 20)
    assert quote_errors(Source.model_validate(data))  # arXiv-nonexclusive: max 15 words
    data["license"] = "CC-BY-4.0"
    assert quote_errors(Source.model_validate(data)) == []  # open license: up to 40 words


def test_quote_count_limit_for_non_open_license(make_source):
    data = make_source()
    data["quotes"].append({"text": "another short quote", "locator": {"kind": "abstract"}})
    assert quote_errors(Source.model_validate(data))


def test_prose_digits_rejected_but_templates_names_and_years_allowed(make_source):
    data = make_source()
    data["explain"]["layman"] = "Since 2022, GPT-4 and Llama 3 reportedly use 20 tokens per parameter."
    errors = prose_errors(Source.model_validate(data), names=["GPT-4", "Llama 3"])
    assert len(errors) == 1 and "20" in errors[0]
    data["explain"]["layman"] = "Since 2022, GPT-4 and Llama 3 follow the rule."
    assert prose_errors(Source.model_validate(data), names=["GPT-4", "Llama 3"]) == []


def test_spelled_out_quantities_are_rejected(make_source):
    data = make_source()
    data["explain"]["layman"] = "Fitted on seventy million parameters, three times more data, and two approaches."
    errors = prose_errors(Source.model_validate(data), names=[])
    flagged = " ".join(errors)
    assert "seventy" in flagged and "million" in flagged and "three times" in flagged
    assert "two approaches" not in flagged


def test_template_resolution(make_source):
    src = Source.model_validate(make_source())
    text = resolve_templates("alpha is {{loss-n-d.alpha}}, A is {{loss-n-d.A:.0f}}", src)
    assert text == "alpha is 0.34, A is 406"


def test_unknown_template_is_an_error(make_source):
    data = make_source()
    data["explain"]["expert"] = "gamma is {{loss-n-d.gamma}}"
    errors = prose_errors(Source.model_validate(data), names=[])
    assert any("gamma" in e for e in errors)
