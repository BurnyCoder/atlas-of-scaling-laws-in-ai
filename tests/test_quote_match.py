"""Tests for quote matching (atlas.verify.match_quote).

Global context: protocol section 5 fixes three verdicts. *verbatim*: an exact substring after
normalization. *near*: every digit token identical and rapidfuzz partial_ratio >= 95. *fail*:
anything else. A misquote that changes a single number must never pass.
"""

from atlas.verify import match_quote

SOURCE = (
    "We find that for compute-optimal training, the model size and the number of training "
    "tokens should be scaled equally: for every doubling of model size the number of training "
    "tokens should also be doubled. Gopher is 4× larger."
)


def test_verbatim_match_ignores_typography():
    result = match_quote("the model size and the number of training tokens should be scaled equally", SOURCE)
    assert result.status == "verbatim"
    assert result.offset is not None and result.offset > 0


def test_near_match_tolerates_small_punctuation_differences():
    # Missing colon and different capitalization: allowed as near-verbatim.
    result = match_quote("The model size and the number of training tokens should be scaled equally for", SOURCE)
    assert result.status == "near"
    assert result.score >= 95


def test_changed_number_fails_even_if_fuzzy_score_is_high():
    result = match_quote("Gopher is 5x larger.", SOURCE)
    assert result.status == "fail"


def test_absent_quote_fails():
    result = match_quote("Scaling laws are dead and data is all you need.", SOURCE)
    assert result.status == "fail"


def test_small_whole_number_context_evidence():
    """A small whole number counts as strong evidence only if words describing it are nearby."""
    from atlas.verify import _keywords, context_evidence

    text = "Section 7 shows results. The doubling time is 7 months for frontier models since 2019."
    snippet, hits = context_evidence(7, _keywords("doubling_months", "Doubling time of the horizon"), [text])
    assert hits >= 2 and "doubling time is 7 months" in snippet
    _, none = context_evidence(7, _keywords("ensemble_size", "Votes per question"), ["See Figure 7 for details."])
    assert none == 0


def test_short_decimals_need_context_too():
    """Review M8: decimals with at most two significant digits (0.47, 0.1, 2.5) occur everywhere,
    so like small whole numbers they need describing words nearby; longer values do not."""
    from atlas.verify import _keywords, _needs_context, context_evidence

    assert _needs_context(0.47) and _needs_context(0.1) and _needs_context(2.5) and _needs_context(7)
    assert not _needs_context(0.0315) and not _needs_context(406.4) and not _needs_context(1.8172)
    text = "Dropout 0.47 was used. The irreducible loss c = 0.47 is shared by the dense and MoE fits."
    snippet, hits = context_evidence(0.47, _keywords("c", "irreducible loss shared"), [text])
    assert hits >= 2 and "irreducible loss c = 0.47" in snippet
    # A leading-zero-free spelling still counts, but a longer number containing the digits does not.
    _, hits_bare = context_evidence(0.47, {"irreducible", "loss"}, ["the irreducible loss is .47 here"])
    assert hits_bare == 2
    _, none = context_evidence(0.47, {"irreducible", "loss"}, ["irreducible loss 0.475"])
    assert none == 0
