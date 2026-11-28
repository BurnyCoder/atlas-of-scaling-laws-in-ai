"""End-to-end smoke test of the built website (Playwright with the installed Chrome).

Global context: serves web/dist under the GitHub Pages base path (atlas.site_server), opens every
route like a reader would, and fails on any console error, uncaught page error, or a page that should
show charts but renders none. Requires `npm --prefix web run build` first; skipped if it is missing.
Playwright docs: https://playwright.dev/python/docs/api/class-page
"""

from __future__ import annotations

import json
from html import escape

import pytest

from atlas.site_server import DIST, serve_dist

pytestmark = pytest.mark.site


@pytest.fixture(scope="module")
def server():
    if not (DIST / "index.html").exists():
        pytest.skip("web/dist not built")
    with serve_dist() as url:
        yield url


def _routes() -> list[tuple[str, bool]]:
    """(hash route, whether it must contain at least one chart) for every page of the site."""
    atlas = json.loads((DIST / "data" / "atlas.json").read_text(encoding="utf-8"))
    routes = [("#/", True), ("#/overview", True), ("#/chapters", False), ("#/tools", False), ("#/sources", False),
              ("#/methodology", False), ("#/glossary", False), ("#/disagreements", False)]
    routes += [("#/tools/compute-optimal", True), ("#/tools/time-horizons", True), ("#/tools/exponents", True), ("#/tools/rl-map", True), ("#/tools/compute-trends", False)]
    routes += [(f"#/chapter/{c['id']}", False) for c in atlas["categories"]]
    for s in atlas["sources"]:
        has_chart = any(law["form"] or law["points"] or law["dataset"] for law in s["laws"])
        routes.append((f"#/source/{s['id']}", has_chart))
    return routes


def test_every_route_renders_without_errors(server):
    playwright = pytest.importorskip("playwright.sync_api")
    failures: list[str] = []
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        errors: list[str] = []
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.goto(server, wait_until="networkidle")
        for route, needs_chart in _routes():
            errors.clear()
            page.goto(server + route, wait_until="networkidle")
            page.wait_for_function("!document.querySelector('main .loading')", timeout=15000)
            page.wait_for_timeout(600)
            charts = page.locator(".js-plotly-plot").count()
            if errors:
                failures.append(f"{route}: {errors}")
            if needs_chart and charts == 0:
                failures.append(f"{route}: expected a chart, found none")
        browser.close()
    assert failures == [], "\n".join(failures)


def test_static_source_pages_exist():
    """Every source has a crawlable static page with citation metadata (atlas.export.write_static_pages)."""
    atlas = json.loads((DIST / "data" / "atlas.json").read_text(encoding="utf-8"))
    for s in atlas["sources"]:
        html = (DIST / "s" / s["id"] / "index.html").read_text(encoding="utf-8")
        assert '<meta name="citation_title"' in html and escape(s["quotes"][0]["text"][:20]) in html
