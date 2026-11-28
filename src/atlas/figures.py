"""Export the site's charts as static figures for the paper and the README.

Global context: the paper and README must not redraw charts with different code (one source of
truth), so this script opens the built site in Chrome (Playwright), switches to the light theme,
and asks Plotly to render chosen charts to SVG (paper) and PNG (README) via the export hook that
web/src/lib/plot.ts exposes as `window.__atlasPlotly`. Plotly.toImage reference:
https://plotly.com/javascript/plotlyjs-function-reference/#plotlytoimage
"""

from __future__ import annotations

import base64
import logging
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from atlas.load import ROOT
from atlas.site_server import serve_dist

log = logging.getLogger(__name__)

PAPER_DIR = ROOT / "reports" / "paper" / "figures"
README_DIR = ROOT / "docs" / "images"


@dataclass(frozen=True)
class Figure:
    name: str
    route: str
    index: int  # which chart on the page (0-based, in document order)
    width: int
    height: int
    caption: str


FIGURES = [
    Figure("atlas-map", "#/", 0, 1200, 520, "The atlas map: every source by publication date and chapter; marker shape encodes claim strength."),
    Figure("porian-steps", "#/overview", 3, 1000, 560, "From Kaplan to Chinchilla: the compute-optimal model-size exponent after each correction (Porian et al. 2024)."),
    Figure("compute-optimal", "#/tools/compute-optimal", 0, 1100, 560, "Compute-optimal tokens per parameter implied by each published Chinchilla-form loss fit, with Chinchilla's tabulated allocations."),
    Figure("time-horizons", "#/tools/time-horizons", 0, 1100, 560, "METR's 50% time horizons with the atlas's refit of the doubling time (reproduction A1)."),
    Figure("compute-trends", "#/tools/compute-trends", 0, 1100, 560, "Training compute of notable models (Epoch AI) with the atlas's refit of the growth rate (reproduction A2)."),
    Figure("scalerl-overlay", "#/source/khatri2025scalerl", 0, 1100, 560, "ScaleRL: saturating sigmoid fits of RL compute for recipe variants (Table 1 constants)."),
    Figure("rl-map", "#/tools/rl-map", 0, 1000, 540, "RL compute curves placed by asymptote A and midpoint compute C_mid."),
    Figure("o1-test-time", "#/source/openai2024o1", 1, 1000, 520, "o1 AIME accuracy against test-time compute, digitized from the launch post (x in decades above the first point)."),
    Figure("horizon-doublings", "#/disagreements", 0, 1100, 520, "Reported doubling times of agent time horizons over time, with the atlas's refits."),
]


def _save_data_url(data_url: str, path: Path) -> None:
    """Write a Plotly toImage data URL (base64 PNG or URL-encoded SVG) to `path`."""
    header, payload = data_url.split(",", 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    if ";base64" in header:
        path.write_bytes(base64.b64decode(payload))
    else:
        path.write_text(unquote(payload), encoding="utf-8")


def run(names: list[str] | None = None) -> int:
    """Export the selected figures (all by default) to reports/paper/figures and docs/images."""
    from playwright.sync_api import sync_playwright

    selected = [f for f in FIGURES if not names or f.name in names]
    with serve_dist() as url, sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1300, "height": 900})
        page.goto(url, wait_until="networkidle")
        page.evaluate("localStorage.setItem('atlas-theme', 'light')")
        for fig in selected:
            page.goto(url + fig.route, wait_until="networkidle")
            page.reload(wait_until="networkidle")  # apply the stored light theme
            # Chart containers (.chart) exist before Plotly draws them; some pages draw lazily on scroll,
            # so bring the target into view and wait until Plotly has rendered it.
            page.wait_for_function(f"document.querySelectorAll('.chart').length > {fig.index}", timeout=20000)
            page.evaluate("i => document.querySelectorAll('.chart')[i].scrollIntoView({block: 'center'})", fig.index)
            page.wait_for_function(f"document.querySelectorAll('.chart')[{fig.index}].classList.contains('js-plotly-plot')", timeout=20000)
            page.wait_for_timeout(1200)
            for fmt, folder in (("svg", PAPER_DIR), ("png", README_DIR)):
                data_url = page.evaluate(
                    """([i, fmt, w, h]) => window.__atlasPlotly.toImage(
                        document.querySelectorAll('.chart')[i], {format: fmt, width: w, height: h, scale: fmt === 'png' ? 2 : 1})""",
                    [fig.index, fmt, fig.width, fig.height],
                )
                _save_data_url(data_url, folder / f"{fig.name}.{fmt}")
            log.info("exported %s (%s)", fig.name, fig.route)
        browser.close()
    return 0
