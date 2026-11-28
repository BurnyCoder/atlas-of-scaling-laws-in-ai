"""Serve the built website (web/dist) locally under its GitHub Pages base path.

Global context: the smoke test (tests/test_site_smoke.py) and the figure exporter (atlas.figures)
both open the production build in Chrome. The build expects to live at /atlas-of-scaling-laws-in-ai/,
so this server strips that prefix before serving files from web/dist.
"""

from __future__ import annotations

import contextlib
import functools
import http.server
import threading
from collections.abc import Iterator
from pathlib import Path

from atlas.load import ROOT

DIST = ROOT / "web" / "dist"
BASE = "/atlas-of-scaling-laws-in-ai/"


class _BaseHandler(http.server.SimpleHTTPRequestHandler):
    """Serve DIST at BASE and stay quiet."""

    def translate_path(self, path: str) -> str:
        if path.startswith(BASE):
            path = "/" + path[len(BASE) :]
        return super().translate_path(path)

    def log_message(self, *args) -> None:  # noqa: D401 (silence per-request logging)
        pass


@contextlib.contextmanager
def serve_dist(dist: Path = DIST) -> Iterator[str]:
    """Serve `dist` on a free localhost port; yields the site's base URL."""
    if not (dist / "index.html").exists():
        raise FileNotFoundError(f"{dist} has no index.html; run `npm --prefix web run build` first")
    handler = functools.partial(_BaseHandler, directory=str(dist))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}{BASE}"
    finally:
        httpd.shutdown()
