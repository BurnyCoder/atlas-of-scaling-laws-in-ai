"""Curation policy: quote limits, the no-hand-typed-numbers prose rule, and template resolution.

Global context: reports/preregistration.md §4 fixes these rules, and they are enforced here so
that a violation fails `atlas build` and pytest instead of relying on reviewer attention:

* quotes: at most 1 quote of <=15 words for sources that are not openly licensed; up to 3 quotes
  of <=40 words for CC BY / CC0 sources (short attributed scholarly quotation);
* prose (explanations, summaries, caveats): no digits except inside {{law_id.param[:fmt]}}
  templates, in allow-listed model names (data/names.yaml, e.g. "GPT-4"), or in calendar years.
  Templates resolve to stored, located constants at export time.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from atlas.schema import OPEN_QUOTE_LICENSES, Source

MAX_WORDS_OPEN, MAX_QUOTES_OPEN = 40, 3
MAX_WORDS_CLOSED, MAX_QUOTES_CLOSED = 15, 1

_TEMPLATE = re.compile(r"\{\{\s*([A-Za-z0-9_\-]+)\.([A-Za-z0-9_]+)\s*(?::\s*([^}]+?))?\s*\}\}")
_YEAR = re.compile(r"\b(?:19[5-9]\d|20[0-3]\d)s?\b")  # calendar years 1950-2039 (and decades like 2010s)
# Structural references inside a paper ("Approaches 1 and 2", "Figure 4", "Table A3") are labels,
# not quantities.
_REFERENCE = re.compile(
    r"\b(?:Approach(?:es)?|Figures?|Fig\.|Tables?|Eqs?\.|Equations?|Sections?|Sec\.|Appendix|Version|[Aa]nalys[ie]s)"
    r"\s+[A-Z]?\d+(?:\.\d+)*(?:\s*(?:,|and|&|-|to)\s*[A-Z]?\d+(?:\.\d+)*)*"
)
_DIGIT = re.compile(r"\d[\d.,]*")
# Spelled-out quantities would bypass the digit rule, so magnitudes and multipliers in words are
# flagged too. Small counts ("two approaches", "one half") remain allowed.
_NUMBER_WORDS = re.compile(
    r"\b(?:eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty"
    r"|sixty|seventy|eighty|ninety|hundreds?|thousands?|millions?|billions?|trillions?|dozens?"
    r"|(?:two|three|four|five|six|seven|eight|nine|ten)[\s-]+(?:times|fold)|(?:two|three|four|five|six|seven|eight|nine|ten)fold)\b",
    re.I,
)


def quote_errors(source: Source) -> list[str]:
    """Return violations of the license-dependent quote limits for one source."""
    is_open = source.license in OPEN_QUOTE_LICENSES
    max_words = MAX_WORDS_OPEN if is_open else MAX_WORDS_CLOSED
    max_quotes = MAX_QUOTES_OPEN if is_open else MAX_QUOTES_CLOSED
    errors = []
    if len(source.quotes) > max_quotes:
        errors.append(f"{source.id}: {len(source.quotes)} quotes > {max_quotes} allowed for license {source.license}")
    for i, quote in enumerate(source.quotes):
        n_words = len(quote.text.split())
        if n_words > max_words:
            errors.append(f"{source.id}: quotes.{i} has {n_words} words > {max_words} for license {source.license}")
    return errors


def prose_fields(source: Source) -> Iterator[tuple[str, str]]:
    """Yield (path, text) for every prose field subject to the no-hand-typed-numbers rule."""
    yield "explain.layman", source.explain.layman
    yield "explain.expert", source.explain.expert
    for i, caveat in enumerate(source.caveats):
        yield f"caveats.{i}.text", caveat.text
    for i, dispute in enumerate(source.disputes):
        yield f"disputes.{i}.note", dispute.note
    for i, law in enumerate(source.laws):
        yield f"laws.{i}.summary", law.summary
        yield f"laws.{i}.notes", law.notes


def _lookup(source: Source, law_id: str, param: str) -> float | None:
    """Value of a constant or reported statistic `param` of law `law_id`, or None if absent."""
    for law in source.laws:
        if law.id == law_id:
            if param in law.params:
                return law.params[param].value
            if param in law.stats:
                return law.stats[param].value
    return None


def format_number(value: float, fmt: str | None = None) -> str:
    """Format a constant for prose: explicit format spec, else up to 4 significant digits."""
    if fmt:
        return format(value, fmt)
    if value != 0 and (abs(value) >= 1e5 or abs(value) < 1e-3):
        return f"{value:.3g}".replace("e+", "e")
    return f"{value:.4g}"


def prose_errors(source: Source, names: list[str]) -> list[str]:
    """Return digits in prose that are not templates, allow-listed names or years; and bad templates."""
    errors = []
    # Longest names first so "Claude 3.7 Sonnet" is removed before "Claude 3".
    ordered_names = sorted(names, key=len, reverse=True)
    for path, text in prose_fields(source):
        for match in _TEMPLATE.finditer(text):
            law_id, param, _ = match.groups()
            if _lookup(source, law_id, param) is None:
                errors.append(f"{source.id}: {path}: template {{{{{law_id}.{param}}}}} does not resolve")
        stripped = _TEMPLATE.sub(" ", text)
        for name in ordered_names:
            stripped = stripped.replace(name, " ")
        stripped = _YEAR.sub(" ", stripped)
        stripped = _REFERENCE.sub(" ", stripped)
        for digit in _DIGIT.findall(stripped):
            errors.append(f"{source.id}: {path}: hand-typed number '{digit.rstrip('.,')}' (use a template)")
        for word in _NUMBER_WORDS.findall(stripped):
            errors.append(f"{source.id}: {path}: spelled-out quantity '{word}' (use a template or rephrase)")
    return errors


def resolve_templates(text: str, source: Source) -> str:
    """Replace {{law_id.param[:fmt]}} with the stored constant (errors are caught by prose_errors)."""

    def _sub(match: re.Match[str]) -> str:
        law_id, param, fmt = match.groups()
        value = _lookup(source, law_id, param)
        return match.group(0) if value is None else format_number(value, fmt)

    return _TEMPLATE.sub(_sub, text)
