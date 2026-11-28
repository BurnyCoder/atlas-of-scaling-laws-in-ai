"""Polite, cached retrieval of source texts with a fallback chain.

Global context: atlas.verify needs the text of every source to check quotes and constants.
Retrieval order (reports/preregistration.md §5):

1. arXiv papers: the pinned version's arXiv HTML (https://info.arxiv.org/about/accessible_HTML.html),
   then ar5iv (https://ar5iv.labs.arxiv.org/), then the PDF's text via pypdfium2.
2. Other pages: plain httpx GET; if blocked (HTTP 403/429) or nearly empty, Playwright driving the
   installed Chrome (https://playwright.dev/python/docs/browsers#google-chrome--microsoft-edge);
   then the raw Wayback Machine snapshot (the `id_` flag returns the archived bytes unmodified,
   https://en.wikipedia.org/wiki/Help:Using_the_Wayback_Machine#Specific_archive_copy).

arxiv.org is throttled to one request per ATLAS_ARXIV_DELAY_S seconds, as arXiv's terms ask
(https://info.arxiv.org/help/api/tou.html). Fetched texts are cached under cache/ (gitignored):
full texts of copyrighted pages are kept locally and never committed.
"""

from __future__ import annotations

import hashlib
import io
import json
import logging
import os
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)

DEFAULT_UA = "Mozilla/5.0 (compatible; atlas-of-scaling-laws-verifier/0.1)"
MIN_TEXT_CHARS = 400  # below this, a page is treated as a JS shell and the next fallback is tried

# arXiv's license links -> the License literals in atlas.schema.
ARXIV_LICENSES = {
    "creativecommons.org/licenses/by/4.0": "CC-BY-4.0",
    "creativecommons.org/licenses/by-sa/4.0": "CC-BY-SA-4.0",
    "creativecommons.org/licenses/by-nc/4.0": "CC-BY-NC-4.0",
    "creativecommons.org/licenses/by-nc-sa/4.0": "CC-BY-NC-SA-4.0",
    "creativecommons.org/licenses/by-nc-nd/4.0": "CC-BY-NC-ND-4.0",
    "creativecommons.org/licenses/by-nd/4.0": "CC-BY-ND-4.0",
    "creativecommons.org/publicdomain/zero/1.0": "CC0-1.0",
    "arxiv.org/licenses/nonexclusive-distrib/1.0": "arXiv-nonexclusive",
}


@dataclass
class Fetched:
    """Result of retrieving one document as text."""

    url: str  # what was requested
    final_url: str  # after redirects / the fallback actually used
    status: int  # HTTP status of the final attempt (0 if no HTTP request succeeded)
    method: str  # arxiv-html | ar5iv | arxiv-pdf | httpx | playwright | wayback | failed
    text: str  # visible text (scripts and styles removed; MathML replaced by its LaTeX alttext)
    extra_text: str  # text found inside <script> tags (some sites ship article text as JSON)
    is_pdf: bool
    content_sha256: str
    fetched_at: str
    blocked: bool  # True if the site refused automated access (403/429) on the direct route
    license_hint: str = ""  # Creative Commons license linked from the raw HTML, if any


def html_to_text(html: str) -> tuple[str, str]:
    """Return (visible_text, script_text) for an HTML page.

    MathML elements are replaced by their `alttext` (the LaTeX source in arXiv HTML), so equation
    constants such as "E=1.69" stay searchable.
    """
    soup = BeautifulSoup(html, "lxml")
    for math in soup.find_all("math"):
        math.replace_with(" " + (math.get("alttext") or math.get_text(" ")) + " ")
    scripts = " ".join(s.get_text(" ") for s in soup.find_all("script"))
    for tag in soup.find_all(["script", "style", "noscript", "svg", "template"]):
        tag.decompose()
    visible = soup.get_text(" ")
    # Article text embedded in JSON uses \uXXXX escapes and escaped quotes; decode the common ones.
    scripts = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), scripts)
    scripts = scripts.replace('\\"', '"').replace("\\n", " ")
    return visible, scripts


def pdf_to_text(data: bytes) -> str:
    """Extract text from PDF bytes with pypdfium2 (https://pypdfium2.readthedocs.io/)."""
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(io.BytesIO(data))
    try:
        return "\n".join(page.get_textpage().get_text_range() for page in pdf)
    finally:
        pdf.close()


class Fetcher:
    """Cached fetcher implementing the fallback chain described in the module docstring."""

    def __init__(self, cache_dir: Path | None = None, user_agent: str | None = None, arxiv_delay: float | None = None):
        self.cache_dir = Path(cache_dir or os.environ.get("ATLAS_CACHE_DIR", "cache"))
        self.user_agent = user_agent or os.environ.get("ATLAS_USER_AGENT", DEFAULT_UA)
        self.arxiv_delay = float(arxiv_delay if arxiv_delay is not None else os.environ.get("ATLAS_ARXIV_DELAY_S", 3))
        self.client = httpx.Client(
            headers={"User-Agent": self.user_agent}, follow_redirects=True, timeout=httpx.Timeout(45.0)
        )

    # ------------------------------------------------------------------ cache
    def _cache_path(self, key: str) -> Path:
        return self.cache_dir / f"{hashlib.sha1(key.encode()).hexdigest()}.json"

    def _cached(self, key: str) -> Fetched | None:
        path = self._cache_path(key)
        if path.exists():
            return Fetched(**json.loads(path.read_text(encoding="utf-8")))
        return None

    def _store(self, key: str, fetched: Fetched) -> Fetched:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._cache_path(key).write_text(json.dumps(asdict(fetched)), encoding="utf-8")
        return fetched

    # ------------------------------------------------------------------ HTTP
    def _arxiv_throttle(self) -> None:
        """Wait so that all processes sharing the cache make at most one arXiv request per delay.

        Several curation processes may run at once, so the last-request time lives in a file guarded
        by an exclusive lock file (os.O_EXCL creation is atomic on Windows and POSIX).
        """
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        lock, stamp = self.cache_dir / ".arxiv.lock", self.cache_dir / ".arxiv.last"
        while True:
            try:
                fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                break
            except FileExistsError:
                if time.time() - lock.stat().st_mtime > 60:  # stale lock from a crashed process
                    lock.unlink(missing_ok=True)
                time.sleep(0.2)
        try:
            last = float(stamp.read_text()) if stamp.exists() else 0.0
            wait = self.arxiv_delay - (time.time() - last)
            if wait > 0:
                time.sleep(wait)
            stamp.write_text(str(time.time()))
        finally:
            os.close(fd)
            lock.unlink(missing_ok=True)

    def _http_get(self, url: str) -> httpx.Response | None:
        """GET with arXiv throttling; returns None on network errors (logged)."""
        if urlparse(url).netloc.endswith("arxiv.org"):
            self._arxiv_throttle()
        try:
            response = self.client.get(url)
            log.info("GET %s -> %s (%d bytes)", url, response.status_code, len(response.content))
            return response
        except httpx.HTTPError as exc:
            log.warning("GET %s failed: %s", url, exc)
            return None

    def _make(self, url: str, final_url: str, status: int, method: str, body: bytes, is_pdf: bool, blocked: bool) -> Fetched:
        hint = ""
        if is_pdf:
            text, extra = pdf_to_text(body), ""
        else:
            html = body.decode("utf-8", errors="replace")
            text, extra = html_to_text(html)
            hint = page_license(html) or ""
        return Fetched(
            url=url,
            final_url=final_url,
            status=status,
            method=method,
            text=text,
            extra_text=extra,
            is_pdf=is_pdf,
            content_sha256=hashlib.sha256(body).hexdigest(),
            fetched_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            blocked=blocked,
            license_hint=hint,
        )

    def _playwright(self, url: str) -> tuple[int, str, bytes] | None:
        """Render a page in the installed Chrome; returns (status, final_url, html bytes)."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return None
        try:
            with sync_playwright() as p:
                path = os.environ.get("ATLAS_CHROME_PATH") or None
                browser = p.chromium.launch(channel=None if path else "chrome", executable_path=path, headless=True)
                page = browser.new_page(user_agent=self.user_agent)
                response = page.goto(url, wait_until="networkidle", timeout=60000)
                html = page.content()
                status = response.status if response else 0
                final = page.url
                browser.close()
                log.info("playwright %s -> %s", url, status)
                return status, final, html.encode("utf-8")
        except Exception as exc:  # noqa: BLE001 (any browser failure means: try the next fallback)
            log.warning("playwright %s failed: %s", url, exc)
            return None

    # ------------------------------------------------------------------ public API
    def page(self, url: str, refresh: bool = False) -> Fetched:
        """Fetch a non-arXiv page through httpx -> Playwright -> Wayback."""
        key = f"page:{url}"
        if not refresh and (hit := self._cached(key)):
            return hit
        blocked = False
        response = self._http_get(url)
        if response is not None:
            blocked = response.status_code in (403, 429)
            is_pdf = "pdf" in response.headers.get("content-type", "")
            if response.status_code == 200:
                fetched = self._make(url, str(response.url), 200, "httpx", response.content, is_pdf, False)
                if is_pdf or len(fetched.text) >= MIN_TEXT_CHARS:
                    return self._store(key, fetched)
        rendered = self._playwright(url)
        if rendered and rendered[0] == 200:
            fetched = self._make(url, rendered[1], 200, "playwright", rendered[2], False, blocked)
            if len(fetched.text) >= MIN_TEXT_CHARS:
                return self._store(key, fetched)
        wayback = f"https://web.archive.org/web/2026id_/{url}"
        response = self._http_get(wayback)
        if response is not None and response.status_code == 200:
            return self._store(key, self._make(url, str(response.url), 200, "wayback", response.content, False, blocked))
        status = response.status_code if response is not None else 0
        return Fetched(url, url, status, "failed", "", "", False, "", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), blocked)

    def arxiv(self, arxiv_id: str, version: int | None, refresh: bool = False) -> Fetched:
        """Fetch an arXiv paper's text: arXiv HTML -> ar5iv -> PDF, for the pinned version."""
        v = f"v{version}" if version else ""
        key = f"arxiv:{arxiv_id}{v}"
        if not refresh and (hit := self._cached(key)):
            return hit
        attempts = [
            (f"https://arxiv.org/html/{arxiv_id}{v}", "arxiv-html", False),
            (f"https://ar5iv.labs.arxiv.org/html/{arxiv_id}", "ar5iv", False),
            (f"https://arxiv.org/pdf/{arxiv_id}{v}", "arxiv-pdf", True),
        ]
        last_status = 0
        for url, method, is_pdf in attempts:
            response = self._http_get(url)
            if response is None:
                continue
            last_status = response.status_code
            # ar5iv answers 200 with a placeholder page for papers it could not convert.
            if response.status_code == 200 and (is_pdf or b"ltx_document" in response.content):
                return self._store(key, self._make(url, str(response.url), 200, method, response.content, is_pdf, False))
        return Fetched(arxiv_id, arxiv_id, last_status, "failed", "", "", False, "", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), False)

    def arxiv_meta(self, arxiv_id: str, refresh: bool = False) -> dict:
        """Title, authors, first-version date, latest version and license from the arXiv abs page."""
        key = f"arxiv-meta:{arxiv_id}"
        path = self._cache_path(key)
        if not refresh and path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        response = self._http_get(f"https://arxiv.org/abs/{arxiv_id}")
        if response is None or response.status_code != 200:
            return {"error": f"abs page status {getattr(response, 'status_code', 0)}"}
        meta = parse_arxiv_abs(response.text)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(meta), encoding="utf-8")
        return meta


def parse_arxiv_abs(html: str) -> dict:
    """Parse the metadata of an arXiv abstract page (Highwire `citation_*` meta tags + history)."""
    soup = BeautifulSoup(html, "lxml")
    title = (soup.find("meta", attrs={"name": "citation_title"}) or {}).get("content", "")
    authors = [m.get("content", "") for m in soup.find_all("meta", attrs={"name": "citation_author"})]
    history = soup.find(class_="submission-history")
    history_text = history.get_text(" ") if history else ""
    versions = [int(v) for v in re.findall(r"\[v(\d+)\]", history_text)]
    first = re.search(r"\[v1\]\s+\w{3},\s+(\d{1,2}\s+\w{3}\s+\d{4})", history_text)
    first_date = time.strftime("%Y-%m-%d", time.strptime(first.group(1), "%d %b %Y")) if first else ""
    license_id = "unknown"
    for link in soup.find_all("a", href=True):
        href = link["href"]
        for pattern, lic in ARXIV_LICENSES.items():
            if pattern in href:
                license_id = lic
                break
        if license_id != "unknown":
            break
    return {"title": title, "authors": authors, "first_date": first_date, "latest_version": max(versions, default=0), "license": license_id}


def page_license(html_text: str) -> str | None:
    """Best-effort license hint for non-arXiv pages: a Creative Commons link, else None."""
    match = re.search(r"creativecommons\.org/(licenses/[a-z\-]+/\d\.\d|publicdomain/zero/1\.0)", html_text)
    if not match:
        return None
    return ARXIV_LICENSES.get("creativecommons.org/" + match.group(1), "unknown")
