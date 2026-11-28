"""Offline tests for HTML/arXiv parsing in atlas.fetch (no network).

Global context: verification depends on turning fetched pages into searchable text without losing
equation constants (arXiv HTML renders math as MathML with LaTeX alttext) and on reading the
license and first-version date from arXiv abstract pages.
"""

from atlas.fetch import html_to_text, parse_arxiv_abs

ARXIV_HTML = """<html><body><div class="ltx_document"><p>We fit
<math alttext="E=1.69,\\;A=406.4"><mi>E</mi></math> to the data.</p>
<script>var x = "{\\"t\\": \\"tokens explain 80% of the variance\\"}";</script></div></body></html>"""

ABS_HTML = """<html><head>
<meta name="citation_title" content="Training Compute-Optimal Large Language Models">
<meta name="citation_author" content="Hoffmann, Jordan"><meta name="citation_author" content="Borgeaud, Sebastian">
</head><body><div class="submission-history">[v1] Tue, 29 Mar 2022 18:00:00 UTC (1,000 KB)</div>
<div class="abs-license"><a href="http://arxiv.org/licenses/nonexclusive-distrib/1.0/">view license</a></div></body></html>"""


def test_mathml_alttext_is_kept_and_scripts_separated():
    visible, scripts = html_to_text(ARXIV_HTML)
    assert "E=1.69" in visible and "406.4" in visible
    assert "variance" not in visible
    assert "tokens explain 80% of the variance" in scripts


def test_parse_arxiv_abs_page():
    meta = parse_arxiv_abs(ABS_HTML)
    assert meta["title"] == "Training Compute-Optimal Large Language Models"
    assert meta["authors"][0] == "Hoffmann, Jordan"
    assert meta["first_date"] == "2022-03-29"
    assert meta["latest_version"] == 1
    assert meta["license"] == "arXiv-nonexclusive"
