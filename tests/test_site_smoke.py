"""End-to-end smoke test of the built website (Playwright with the installed Chrome).

Global context: serves web/dist under the GitHub Pages base path, opens every route like a reader
would, and fails on any console error, uncaught page error, or a page that should show charts but
renders none. Requires `npm --prefix web run build` first; skipped if the build is missing.
Playwright docs: https://playwright.dev/python/docs/api/class-page
"""

from __future__ import annotations

import functools
import http.server
import json
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web" / "dist"
BASE = "/atlas-of-scaling-laws-in-ai/"

pytestmark = pytest.mark.site


class _BaseHandler(http.server.SimpleHTTPRequestHandler):
    """Serve DIST at BASE (strip the Pages sub-path) and stay quiet."""

    def translate_path(self, path: str) -> str:
        if path.startswith(BASE):
            path = "/" + path[len(BASE):]
        return super().translate_path(path)

    def log_message(self, *args) -> None:  # noqa: D401 (silence request logging)
        pass


@pytest.fixture(scope="module")
def server():
    if not (DIST / "index.html").exists():
        pytest.skip("web/dist not built")
    handler = functools.partial(_BaseHandler, directory=str(DIST))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}{BASE}"
    httpd.shutdown()


def _routes() -> list[tuple[str, bool]]:
    """(hash route, whether it must contain at least one chart) for every page of the site."""
    atlas = json.loads((DIST / "data" / "atlas.json").read_text(encoding="utf-8")) if (DIST / "data" / "atlas.json").exists() else {"sources": [], "categories": []}
    routes = [("#/", True), ("#/chapters", False), ("#/tools", False), ("#/tools/compute-optimal", True), ("#/sources", False),
              ("#/methodology", False), ("#/glossary", False), ("#/disagreements", False)]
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
