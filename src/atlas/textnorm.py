"""Text normalization and number detection for source verification.

Global context: `atlas.verify` checks that every curated quote and constant really appears in its
source. Source text comes from HTML (arXiv HTML, ar5iv, blogs) or from PDF text extraction, and the
two differ from the curated YAML in typography only (Unicode minus signs, ligatures, soft hyphens,
thin spaces, curly quotes, the multiplication sign). This module removes exactly those differences
and nothing that changes meaning; in particular digits are never altered.
"""

from __future__ import annotations

import math
import re
import unicodedata

# Characters mapped to ASCII equivalents before comparison. NFKC (below) already folds ligatures
# such as U+FB01 "fi" and most compatibility spaces; this table handles what NFKC keeps.
# Unicode reference for each code point: https://www.unicode.org/charts/
_CHAR_MAP = {
    "−": "-",  # MINUS SIGN, common in arXiv HTML/MathML and PDFs
    "‐": "-",  # HYPHEN
    "‑": "-",  # NON-BREAKING HYPHEN
    "‒": "-",  # FIGURE DASH
    "–": "-",  # EN DASH (ranges such as "3-5")
    "—": "-",  # EM DASH
    "×": "x",  # MULTIPLICATION SIGN, as in "4.5x" or "8.8 x 10^13"
    "⋅": "*",  # DOT OPERATOR
    "·": "*",  # MIDDLE DOT
    "‘": "'",  # LEFT SINGLE QUOTATION MARK
    "’": "'",  # RIGHT SINGLE QUOTATION MARK (also used as apostrophe)
    "“": '"',  # LEFT DOUBLE QUOTATION MARK
    "”": '"',  # RIGHT DOUBLE QUOTATION MARK
    "­": "",  # SOFT HYPHEN: invisible break hint, removed entirely
    "​": "",  # ZERO WIDTH SPACE
}
_TRANSLATE = str.maketrans(_CHAR_MAP)

# LaTeX multiplication operators that appear in math alttext, mapped to the plain-text forms the
# number matcher understands. Only these operators are rewritten; other LaTeX is left as is.
_LATEX_MAP = {"times": " x ", "cdot": " * ", "approx": " ~ ", "sim": " ~ "}
_LATEX_OPS = re.compile(r"\\(times|cdot|approx|sim)(?![A-Za-z])")

# A PDF line break inside a hyphenated word, e.g. "pre-\ntraining" -> "pretraining".
_PDF_HYPHEN_BREAK = re.compile(r"(\w)-\n(\w)")

# Signed decimal numbers with optional thousands separators ("1,500") and decimals ("406.4").
# The thousands group requires exactly three digits so that a list "1.69, 2" is not merged.
_NUMBER = re.compile(r"(?<![\w.])-?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d])|(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][-+]?\d+(?![\d.]))?")


def normalize(text: str, pdf: bool = False) -> str:
    """Return `text` with typographic variation removed and whitespace collapsed.

    `pdf=True` additionally joins words hyphenated across PDF line breaks; this is only safe for
    PDF-extracted text, where a hyphen directly before a newline is almost always a break hyphen.
    """
    # NFKC folds compatibility characters: ligatures, superscript digits, non-breaking and thin
    # spaces become their plain forms (https://unicode.org/reports/tr15/).
    text = unicodedata.normalize("NFKC", text)
    if pdf:
        text = _PDF_HYPHEN_BREAK.sub(r"\1\2", text)
    text = text.translate(_TRANSLATE)
    # LaTeX operators in arXiv-HTML math alttext: "8.8\times 10^{13}" -> "8.8 x 10^{13}".
    text = _LATEX_OPS.sub(lambda m: _LATEX_MAP[m.group(1)], text)
    # Collapse every run of whitespace (spaces, tabs, newlines) to one space.
    return re.sub(r"\s+", " ", text).strip()


def number_tokens(text: str) -> list[float]:
    """Parse every number written in `text` (after normalization) into floats, in order."""
    out: list[float] = []
    for match in _NUMBER.finditer(normalize(text)):
        out.append(float(match.group(0).replace(",", "")))
    return out


# Scale words and suffixes used for counts of parameters, tokens and FLOPs in papers and blogs.
_SCALES = [
    (1e3, "thousand|k"),
    (1e6, "million|M"),
    (1e9, "billion|B|bn"),
    (1e12, "trillion|T"),
]


def _plain(value: float) -> str:
    """Shortest plain decimal for a value: 0.13 -> "0.13", 2.0 -> "2"."""
    return f"{value:.10f}".rstrip("0").rstrip(".")


def _close(a: float, b: float) -> bool:
    """Numbers equal up to float noise (values are compared as written, not rounded)."""
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def _mantissa_exponent(value: float) -> tuple[str, int]:
    """Split a value into its shortest decimal mantissa and base-10 exponent: 8.8e13 -> ("8.8", 13)."""
    mantissa, exponent = f"{value:.12e}".split("e")
    mantissa = mantissa.rstrip("0").rstrip(".")
    return mantissa, int(exponent)


def number_present(value: float, normalized_text: str) -> bool:
    """True if `value` is written in `normalized_text` (output of `normalize`).

    Plain decimals are matched as parsed number tokens. Very large or small values are matched in
    scientific notation, accepting "8.8 x 10^13", "8.8e13", and the PDF form "8.8x1013" whose
    superscript exponent was flattened; mantissa and exponent must both match exactly.
    """
    tokens = number_tokens(normalized_text)
    if any(_close(value, t) for t in tokens):
        return True
    # A positive curated exponent written with its sign inside the exponent: "x^{-0.13}", "x^-0.13".
    if value > 0 and re.search(rf"\^\s*\{{?\s*-\s*{re.escape(_plain(value))}0*(?![\d])", normalized_text):
        return True
    # Magnitudes written with a scale word or suffix: "400 Million", "1.5 Trillion", "70B", "8k".
    for scale, words in _SCALES:
        scaled = value / scale
        if abs(scaled) < 1 or abs(scaled) >= 1e4:
            continue
        number = f"{scaled:.6f}".rstrip("0").rstrip(".")  # 400.0 -> "400", 20.2 -> "20.2"
        # An integer may also be written with a decimal zero ("8.0 Billion").
        pattern = re.escape(number) + (r"(?:\.0+)?" if "." not in number else "0*")  # "72.90B" = 72.9e9
        if re.search(rf"(?<![\w.]){pattern}\s*(?:{words})(?![a-z])", normalized_text, re.I):
            return True
    if value != 0 and (abs(value) >= 1e5 or abs(value) < 1e-3):
        mantissa, exponent = _mantissa_exponent(value)
        # Tables often pad the mantissa: 9.9e24 is printed "9.90e+24", 3e8 as "3.0e8".
        m = re.escape(mantissa) + (r"0*" if "." in mantissa else r"(?:\.0+)?")
        e = str(exponent)
        patterns = [
            rf"{m}\s*[x*]\s*10\s*\^?\s*\{{?\s*\+?{e}(?!\d)",  # 8.8 x 10^13, 8.8x10^{13}, 8.8x1013
            rf"{m}\s*[eE]\s*\+?{e}(?!\d)",  # 8.8e13, 8.8E+13
        ]
        return any(re.search(p, normalized_text) for p in patterns)
    return False
