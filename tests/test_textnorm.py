"""Tests for text normalization and number detection (atlas.textnorm).

Global context: quote and constant verification compares curated YAML against text scraped from
HTML pages and PDFs. These tests pin down the typographic differences we must ignore (Unicode
minus, ligatures, soft hyphens, thin spaces, curly quotes) and the ones we must NOT ignore (digits).
"""

from atlas.textnorm import normalize, number_tokens, number_present


def test_normalize_unicode_typography():
    # U+2212 minus, U+FB01 "fi" ligature, soft hyphen, thin space, curly quotes and an en dash.
    raw = "e−x ﬁt sca­ling 10 B “quoted” 3–5"
    assert normalize(raw) == 'e-x fit scaling 10 B "quoted" 3-5'


def test_normalize_collapses_whitespace_and_times_sign():
    assert normalize("4.5×  faster\n\nthan") == "4.5x faster than"


def test_normalize_pdf_dehyphenation_only_when_requested():
    raw = "compute-\noptimal pre-\ntraining"
    assert normalize(raw, pdf=True) == "computeoptimal pretraining"
    assert normalize(raw) == "compute- optimal pre- training"


def test_number_tokens_parses_signed_decimals_and_thousands():
    assert number_tokens("loss 1.69 and −0.082, 1,500 tool calls") == [1.69, -0.082, 1500.0]


def test_number_present_plain_and_negative():
    text = normalize("E = 1.69, A = 406.4, a = −0.082")
    assert number_present(1.69, text)
    assert number_present(406.4, text)
    assert number_present(-0.082, text)
    assert not number_present(1.7, text)


def test_number_present_scientific_notation_variants():
    assert number_present(8.8e13, normalize("N_c ≈ 8.8 × 10^13 non-embedding"))
    # PDF text often loses the superscript: "8.8×1013".
    assert number_present(8.8e13, normalize("N_c ≈ 8.8×1013"))
    assert number_present(3.1e8, normalize("C_c ~ 3.1e8 PF-days"))
    assert number_present(9.9e24, normalize("280 Billion 9.90e+24 17.2"))
    assert number_present(1.3e28, normalize("10 Trillion 1.30e+28 22515.9"))
    assert number_present(2e8, normalize("B* = 2.0e8 tokens"))
    assert not number_present(8.8e13, normalize("N_c = 8.8 x 10^12"))


def test_number_present_latex_alttext_scientific_notation():
    # arXiv HTML renders math as LaTeX alttext, e.g. "N_{c}\sim 8.8\times 10^{13}" or "2\cdot 10^{8}".
    assert number_present(8.8e13, normalize(r"N_{\mathrm{c}}\sim 8.8\times 10^{13}\penalty"))
    assert number_present(2e8, normalize(r"B_{*}\sim 2\cdot 10^{8}\text{ tokens}"))
    assert number_present(1.6e7, normalize(r"C_{{\rm c}}=1.6\times 10^{7} PF-days"))


def test_number_present_exponent_minus_and_e_notation_and_padding():
    # "(N/N_0)^{-0.13}": the curated alpha is positive; the minus belongs to the exponent notation.
    assert number_present(0.13, normalize(r"L(N)=2.20+(N/6.3e1)^{-0.13}"))
    assert not number_present(0.14, normalize(r"L(N)=2.20+(N/6.3e1)^{-0.13}"))
    # Mid-range e-notation: "7.61e-2" is -0.0761 when signed, and 6.3e1 is 63.
    assert number_present(-0.0761, normalize("d = -7.61e-2 and A = 1.63e-2"))
    assert number_present(63.0, normalize("(N/6.3e1)"))
    # Padded decimals with a scale suffix: 72.9e9 printed as "72.90B".
    assert number_present(72.9e9, normalize("active 72.90B parameters"))


def test_number_present_scale_words_and_suffixes():
    text = normalize("400 Million 1.92e+19 8.0 Billion; 67 Billion 5.76e+23 1.5 Trillion; Chinchilla 70B")
    assert number_present(4e8, text)
    assert number_present(8.0e9, text)
    assert number_present(1.5e12, text)
    assert number_present(7e10, text)
    assert not number_present(6.0e10, text)


def test_number_present_integer_stated_with_trailing_zero():
    # A YAML value 2542.0 must match "2542" in a table.
    assert number_present(2542.0, normalize("C_mid 2542 B 1.92"))
