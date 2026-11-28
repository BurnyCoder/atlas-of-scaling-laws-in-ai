"""Verification of curated quotes, constants and metadata against the sources themselves.

Global context: this is the grounding core of the atlas. Protocol section 5
(reports/preregistration.md) fixes the verdict rules implemented here:

* quote *verbatim*: the normalized quote is an exact substring of the normalized source text;
* quote *near*: all digit tokens identical AND rapidfuzz partial_ratio >= 95;
* quote *fail*: anything else;
* constant *found*: the value is written in the source text (atlas.textnorm.number_present);
  otherwise *manual* if the locator points at an equation image or figure, else *fail*.

Verdicts are written to results/verification.json keyed by a hash of what was checked, so CI can
confirm offline that every quote and constant currently in the YAML has a passing verdict.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from rapidfuzz import fuzz

from atlas.fetch import Fetched, Fetcher
from atlas.schema import Source
from atlas.textnorm import normalize, number_present

log = logging.getLogger(__name__)

NEAR_THRESHOLD = 95.0  # protocol section 5
# Verdicts that satisfy CI. "weak": a common number (small whole number or short decimal) found in
# the text, but with no words describing it nearby; it passes but is flagged on the site and counted
# in the methodology.
PASSING = {"verbatim", "near", "found", "manual", "weak", "ok"}
_DIGITS = re.compile(r"\d+")


@dataclass(frozen=True)
class QuoteMatch:
    """Outcome of matching one quote against one source text."""

    status: str  # "verbatim" | "near" | "fail"
    score: float  # 100 for verbatim, rapidfuzz partial_ratio otherwise
    offset: int | None  # character offset of the match in the normalized source text


def match_quote(quote: str, source_text: str, pdf: bool = False) -> QuoteMatch:
    """Match `quote` against `source_text` using the protocol's verdict rules."""
    q = normalize(quote)
    s = normalize(source_text, pdf=pdf)
    offset = s.find(q)
    if offset >= 0:
        return QuoteMatch("verbatim", 100.0, offset)
    # Fuzzy fallback on lower-cased text. partial_ratio_alignment returns the best-matching
    # window of the longer string (dest_start..dest_end), see
    # https://rapidfuzz.github.io/RapidFuzz/Usage/fuzz.html#partial-ratio-alignment
    alignment = fuzz.partial_ratio_alignment(q.lower(), s.lower())
    if alignment is None:
        return QuoteMatch("fail", 0.0, None)
    window = s[alignment.dest_start : alignment.dest_end]
    # A misquote that changes a number can still score >= 95, so digits must match exactly.
    digits_equal = _DIGITS.findall(q) == _DIGITS.findall(window)
    if alignment.score >= NEAR_THRESHOLD and digits_equal:
        return QuoteMatch("near", round(alignment.score, 2), alignment.dest_start)
    return QuoteMatch("fail", round(alignment.score, 2), alignment.dest_start)


# ---------------------------------------------------------------------------------------------
# Items to verify and their stable keys
# ---------------------------------------------------------------------------------------------


def checkable_items(source: Source) -> Iterator[tuple[str, str, Any]]:
    """Yield (path, kind, payload) for every quote, constant and tabulated point of a source.

    Points with provenance `table` or `text` are checked like constants (both coordinates must be
    written in the source). Digitized, schematic, dataset and equation points are produced by
    reproducible scripts or by evaluating verified constants, so they are not text-matched.
    """
    for i, quote in enumerate(source.quotes):
        yield f"quotes.{i}", "quote", quote
    for li, law in enumerate(source.laws):
        for name, param in law.params.items():
            yield f"laws.{li}.params.{name}", "param", param
        for name, stat in law.stats.items():
            yield f"laws.{li}.stats.{name}", "param", stat
        for pi, point in enumerate(law.points):
            if point.provenance in ("table", "text"):
                yield f"laws.{li}.points.{pi}", "point", point


def item_key(source_id: str, path: str, kind: str, payload: Any) -> str:
    """Hash of what was checked; editing a quote or value invalidates its verdict."""
    if kind == "quote":
        content = payload.text
    elif kind == "param":
        content = repr(float(payload.value))
    elif kind == "point":
        content = f"{float(payload.x)!r},{float(payload.y)!r}"
    else:
        content = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(f"{source_id}|{path}|{kind}|{content}".encode()).hexdigest()


# ---------------------------------------------------------------------------------------------
# Running verification (network) and checking freshness (offline)
# ---------------------------------------------------------------------------------------------


def fetch_source(source: Source, fetcher: Fetcher) -> Fetched:
    """Retrieve the text a source is verified against (pinned arXiv version, else its URL)."""
    if source.arxiv_id:
        return fetcher.arxiv(source.arxiv_id, source.arxiv_version)
    return fetcher.page(source.url)


def _dataset_text(source: Source, path: str) -> tuple[str, str]:
    """(file path, normalized text) of the committed dataset of the law that `path` belongs to."""
    from atlas.load import ROOT

    law = source.laws[int(path.split(".")[1])]
    if law.dataset is None:
        return "", ""
    return law.dataset.file, normalize((ROOT / law.dataset.file).read_text(encoding="utf-8"))


_STOP = {"with", "from", "that", "this", "than", "into", "over", "per", "the", "and", "for", "law", "laws", "stats", "value", "percent", "ratio", "model", "models"}


def _needs_context(value: float) -> bool:
    """Numbers that occur everywhere in a paper, so finding one in the text is weak evidence on its
    own: whole numbers below 100 (section numbers, counts, years' digits) and decimals with at most
    two significant digits, such as 0.47, 0.1 or 2.5 (review M8)."""
    if value == round(value):
        return abs(value) < 100
    if "e" in f"{abs(value):g}":  # very small magnitudes are written distinctively (1e-05, 10^-5)
        return False
    return len(f"{abs(value):.2g}") >= len(f"{abs(value):g}") and float(f"{value:.2g}") == value


def _number_pattern(value: float) -> str:
    """Regex for `value` as written in text: whole numbers as digits; decimals with or without the
    leading zero (0.47 or .47), never as part of a longer number (0.475 or 10.47)."""
    if value == round(value):
        return rf"(?<![\d.]){int(round(value))}(?![\d])"
    whole, frac = f"{abs(value):g}".split(".")
    lead = "0?" if whole == "0" else re.escape(whole)
    sign = "[-−]" if value < 0 else ""
    return rf"(?<![\d.]){sign}{lead}\.{frac}(?![\d])"


def context_evidence(value: float, keywords: set[str], texts: list[str]) -> tuple[str, int]:
    """Best window (about 240 characters) around an occurrence of `value` and how many keywords it contains."""
    pattern = _number_pattern(value)
    best, best_hits = "", 0
    for text in texts:
        for m in re.finditer(pattern, text):
            window = text[max(0, m.start() - 120) : m.end() + 120]
            hits = sum(1 for k in keywords if k in window.lower())
            if hits > best_hits:
                best, best_hits = window, hits
    return best, best_hits


def _keywords(name: str, *extra: str) -> set[str]:
    """Content words from a constant's name, its law's name and its note, for the context check."""
    words = re.findall(r"[a-z]{4,}", " ".join([name.replace("_", " "), *extra]).lower())
    return {w for w in words if w not in _STOP}


def _value_written(value: float, texts: list[str]) -> bool:
    """True if `value` is written in any of the normalized texts."""
    return any(number_present(value, t) for t in texts)


def verify_source(source: Source, fetcher: Fetcher) -> tuple[dict[str, dict], list[str]]:
    """Verify one source; returns (verdicts keyed by item_key, metadata problems)."""
    fetched = fetch_source(source, fetcher)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    texts = [normalize(fetched.text, pdf=fetched.is_pdf)]
    if fetched.extra_text:
        texts.append(normalize(fetched.extra_text))
    if fetched.method == "failed":
        problems = [f"{source.id}: could not retrieve {source.url} (status {fetched.status})"]
    else:
        problems = metadata_problems(source, fetcher)
    verdicts: dict[str, dict] = {}
    for path, kind, payload in checkable_items(source):
        record: dict[str, Any] = {
            "source_id": source.id,
            "path": path,
            "kind": kind,
            "method": fetched.method,
            "fetched_url": fetched.final_url,
            "content_sha256": fetched.content_sha256,
            "verified_at": now,
        }
        if kind == "quote":
            matches = [match_quote(payload.text, t) for t in texts]
            best = max(matches, key=lambda m: m.score, default=QuoteMatch("fail", 0.0, None))
            # Prefer a verbatim/near verdict over a higher-scoring failure from another text.
            passing = [m for m in matches if m.status != "fail"]
            best = max(passing, key=lambda m: m.score) if passing else best
            record.update(status=best.status, score=best.score, offset=best.offset)
        elif kind == "param" and payload.locator.kind == "dataset":
            dataset_text = _dataset_text(source, path)
            record.update(method="dataset-file", fetched_url=dataset_text[0])
            record["status"] = "found" if _value_written(payload.value, [dataset_text[1]]) else "fail"
        elif kind == "param":
            record["status"] = "found" if _value_written(payload.value, texts) else "fail"
            if record["status"] == "found" and _needs_context(payload.value):
                # A common number is only convincing next to words describing it.
                law = source.laws[int(path.split(".")[1])]
                keywords = _keywords(path.split(".")[-1], law.name, payload.note)
                snippet, hits = context_evidence(payload.value, keywords, texts)
                record["context"] = snippet[:240]
                record["context_hits"] = hits
                if hits < 2:  # one shared word is often coincidence
                    # Audit 2: with a manual note, a person located the value, so the verdict is
                    # 'manual'; before, such items kept 'found' although the match was not convincing.
                    record["status"] = "weak" if payload.manual is None else "manual"
                    if payload.manual is not None:
                        record.update(note=payload.manual.note, evidence_url=payload.manual.evidence_url)
        else:  # tabulated point: both coordinates must be written in the source
            ok = _value_written(payload.x, texts) and _value_written(payload.y, texts)
            record["status"] = "found" if ok else "fail"
        if record["status"] == "fail" and getattr(payload, "manual", None) is not None:
            record.update(status="manual", note=payload.manual.note, evidence_url=payload.manual.evidence_url)
        if record["status"] == "fail":
            log.warning("%s %s: FAIL (%s)", source.id, path, kind)
        verdicts[item_key(source.id, path, kind, payload)] = record
    return verdicts, problems


def metadata_problems(source: Source, fetcher: Fetcher) -> list[str]:
    """Compare curated metadata with what the source itself states (arXiv is authoritative)."""
    problems: list[str] = []
    if source.arxiv_id:
        meta = fetcher.arxiv_meta(source.arxiv_id)
        if "error" in meta:
            return [f"{source.id}: arXiv metadata unavailable ({meta['error']})"]
        if normalize(meta["title"]).casefold() != normalize(source.title).casefold():
            problems.append(f"{source.id}: title differs from arXiv: '{meta['title']}'")
        if meta["first_date"] and meta["first_date"] != source.date.isoformat():
            problems.append(f"{source.id}: date {source.date} differs from arXiv v1 date {meta['first_date']}")
        if meta["license"] != source.license:
            problems.append(f"{source.id}: license {source.license} differs from arXiv license {meta['license']}")
        if source.arxiv_version and source.arxiv_version > meta["latest_version"]:
            problems.append(f"{source.id}: pinned v{source.arxiv_version} > latest v{meta['latest_version']}")
        if meta["authors"]:
            last_name = meta["authors"][0].split(",")[0].strip()
            if last_name.casefold() not in normalize(source.authors[0]).casefold():
                problems.append(f"{source.id}: first author '{source.authors[0]}' vs arXiv '{meta['authors'][0]}'")
    else:
        page = fetcher.page(source.url)
        hint = page.license_hint
        if hint and hint != source.license and not source.license_note:
            problems.append(f"{source.id}: page links license {hint} but YAML says {source.license}")
    return problems


def load_verdicts(path: Path) -> dict[str, dict]:
    """Read results/verification.json (empty if it does not exist yet)."""
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("items", {})


def save_verdicts(path: Path, items: dict[str, dict], problems: list[str]) -> None:
    """Write verdicts sorted by key, so diffs of results/verification.json stay readable."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "metadata_problems": sorted(problems),
        "items": dict(sorted(items.items())),
    }
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def freshness_errors(sources: list[Source], verdicts: dict[str, dict]) -> list[str]:
    """Offline CI check: every current item must have a passing verdict for its exact content."""
    errors = []
    for src in sources:
        for path, kind, payload in checkable_items(src):
            record = verdicts.get(item_key(src.id, path, kind, payload))
            if record is None:
                errors.append(f"{src.id}: {path}: no verdict for current content (run `uv run atlas verify`)")
            elif record["status"] not in PASSING:
                errors.append(f"{src.id}: {path}: verdict '{record['status']}'")
    return errors


def item_statuses(source: Source, verdicts: dict[str, dict]) -> dict[str, dict]:
    """Map item path -> {status, method, verified_at} for the site's verification badges."""
    out = {}
    for path, kind, payload in checkable_items(source):
        record = verdicts.get(item_key(source.id, path, kind, payload))
        if record is None:
            out[path] = {"status": "missing", "method": "", "verified_at": ""}
        else:
            out[path] = {
                "status": record["status"],
                "method": record.get("method", ""),
                "verified_at": record.get("verified_at", ""),
                "context": record.get("context", ""),
            }
    return out
