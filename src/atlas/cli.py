"""Command-line entry point: `uv run atlas <command>`.

Global context: this is the one wrapper that wires the pipeline phases together.
* build:   load + validate (atlas.load) -> generate forms and types -> export (atlas.export).
           With --strict, every quote, constant and tabulated point must also have a passing
           verdict. CI runs `build --strict` offline.
* verify:  fetch sources and write verdicts to results/verification.json (network).
* digitize: re-read figure points from calibration files (downloads the image, checks sha256).
* grep:    print snippets around regex matches in a source's text (curation aid).
* meta:    print arXiv metadata for an id (title, authors, v1 date, latest version, license),
           as an aid when curating a new source.
* figures: export the site's charts as SVG/PNG for the paper and README (needs a built site).
* hf-export: write the Hugging Face dataset files to build/hf.
* paper:   build reports/paper.pdf (generated tables, site figures, bibliography from sources).
* report:  regenerate the numeric blocks of README.md and reports/ from data and results.
* derive:  the reproductions (A1 METR, A2 Epoch), A3 consistency checks, the review error rates and the verification negative control, see atlas.derive.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from atlas.load import ROOT, load_all

log = logging.getLogger("atlas")
VERDICTS = ROOT / "results" / "verification.json"


def cmd_build(args: argparse.Namespace) -> int:
    from atlas.export import write_export
    from atlas.verify import freshness_errors, load_verdicts

    atlas = load_all()
    verdicts = load_verdicts(VERDICTS)
    stale = freshness_errors(atlas.sources, verdicts)
    for line in stale:
        log.warning("verification: %s", line)
    if stale and args.strict:
        log.error("%d items lack a passing verdict; run `uv run atlas verify`", len(stale))
        return 1
    written = write_export(atlas, verdicts)
    for path in written:
        log.debug("wrote %s", path.relative_to(ROOT))
    log.info("wrote %d files (atlas.json, schema, generated forms, results, static pages)", len(written))
    log.info("built atlas: %d sources, %d forms", len(atlas.sources), len(atlas.forms))
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    from atlas.fetch import Fetcher
    from atlas.verify import load_verdicts, save_verdicts, verify_source

    if args.source:
        from atlas.load import load_selected

        atlas = load_selected(args.source)  # other files may be mid-edit; check only these
    else:
        atlas = load_all()
    selected = [s for s in atlas.sources if not args.source or s.id in args.source]
    verdicts = load_verdicts(VERDICTS)
    selected_ids = {s.id for s in selected}
    # Drop old verdicts of re-verified sources so removed items do not linger.
    verdicts = {k: v for k, v in verdicts.items() if v.get("source_id") not in selected_ids}
    previous = json.loads(VERDICTS.read_text(encoding="utf-8")).get("metadata_problems", []) if VERDICTS.exists() else []
    problems = [p for p in previous if p.split(":")[0] not in selected_ids]
    fetcher = Fetcher()
    n_fail = 0
    for src in selected:
        new, meta_problems = verify_source(src, fetcher)
        verdicts.update(new)
        problems += meta_problems
        fails = [v["path"] for v in new.values() if v["status"] == "fail"]
        n_fail += len(fails)
        log.info("%-28s %3d items, %d fail %s", src.id, len(new), len(fails), fails if fails else "")
        for p in meta_problems:
            log.warning("metadata: %s", p)
    if args.no_save:
        log.info("verification (not saved): %d failing items, %d metadata problems", n_fail, len(problems))
        return 1 if (n_fail or problems) else 0
    save_verdicts(VERDICTS, verdicts, problems)
    log.info("verification: %d failing items, %d metadata problems -> %s", n_fail, len(problems), VERDICTS.relative_to(ROOT))
    return 1 if (n_fail or problems) else 0


def cmd_grep(args: argparse.Namespace) -> int:
    """Print normalized snippets around regex matches in a source's text (curation aid)."""
    import re

    from atlas.fetch import Fetcher
    from atlas.textnorm import normalize

    fetcher = Fetcher()
    target = args.target
    doc = fetcher.page(target) if target.startswith("http") else fetcher.arxiv(target, args.version)
    text = normalize(doc.text, pdf=doc.is_pdf)
    extra = normalize(doc.extra_text) if doc.extra_text else ""
    print(f"# {doc.method} {doc.status} {doc.final_url} chars={len(text)} license_hint={doc.license_hint or '-'}")
    for pattern in args.patterns:
        for label, body in (("text", text), ("scripts", extra)):
            hits = list(re.finditer(pattern, body))
            if not hits:
                continue
            print(f"\n## /{pattern}/ in {label}: {len(hits)} hits")
            for m in hits[: args.max]:
                print("...", body[max(0, m.start() - args.context) : m.end() + args.context], "...\n")
    return 0


def cmd_meta(args: argparse.Namespace) -> int:
    from atlas.fetch import Fetcher

    print(json.dumps(Fetcher().arxiv_meta(args.arxiv_id, refresh=args.refresh), indent=2, ensure_ascii=False))
    return 0


def cmd_digitize(args: argparse.Namespace) -> int:
    from atlas.digitize import run

    for path in args.files:
        run(Path(path))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    from atlas import report

    return report.run()


def cmd_figures(args: argparse.Namespace) -> int:
    from atlas import figures

    return figures.run(args.names)


def cmd_hf_export(args: argparse.Namespace) -> int:
    from atlas import hf

    return hf.run()


def cmd_paper(args: argparse.Namespace) -> int:
    from atlas import paper

    return paper.run()


def cmd_derive(args: argparse.Namespace) -> int:
    from atlas import derive

    return derive.run(args.analysis)


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, set up logging and run one command."""
    from atlas.logging_setup import setup_logging

    # On Windows the console defaults to a legacy code page; source text with Greek letters or
    # math symbols would raise or be dropped when printed (seen with `atlas grep`). Force UTF-8.
    # https://docs.python.org/3/library/io.html#io.TextIOWrapper.reconfigure
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(prog="atlas", description=__doc__.splitlines()[0])
    parser.add_argument("-v", "--verbose", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("build", help="validate data and export the website data")
    p.add_argument("--strict", action="store_true", help="fail if any item lacks a passing verdict")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("verify", help="fetch sources and verify quotes, constants and metadata")
    p.add_argument("--source", nargs="*", help="only these source ids")
    p.add_argument("--no-save", action="store_true", help="report without writing results/verification.json")
    p.set_defaults(func=cmd_verify)
    p = sub.add_parser("grep", help="print snippets around regex matches in a source text (curation aid)")
    p.add_argument("target", help="arXiv id (e.g. 2203.15556) or URL")
    p.add_argument("patterns", nargs="+", help="Python regular expressions")
    p.add_argument("--version", type=int, default=None, help="arXiv version to read (default: latest)")
    p.add_argument("--context", type=int, default=240, help="characters of context on each side")
    p.add_argument("--max", type=int, default=6, help="maximum hits per pattern")
    p.set_defaults(func=cmd_grep)
    p = sub.add_parser("meta", help="print arXiv metadata for an id")
    p.add_argument("arxiv_id")
    p.add_argument("--refresh", action="store_true")
    p.set_defaults(func=cmd_meta)
    p = sub.add_parser("digitize", help="digitize figure points from calibration files (network)")
    p.add_argument("files", nargs="+", help="digitize/<source>/<figure>.yaml files")
    p.set_defaults(func=cmd_digitize)
    p = sub.add_parser("report", help="regenerate numeric blocks in README.md and reports/")
    p.set_defaults(func=cmd_report)
    p = sub.add_parser("figures", help="export site charts to reports/paper/figures (SVG) and docs/images (PNG)")
    p.add_argument("names", nargs="*", help="figure names (default: all)")
    p.set_defaults(func=cmd_figures)
    p = sub.add_parser("hf-export", help="write the Hugging Face dataset (CSV tables, atlas.json, card) to build/hf")
    p.set_defaults(func=cmd_hf_export)
    p = sub.add_parser("paper", help="build reports/paper.pdf from reports/paper/paper.md (pandoc + typst)")
    p.set_defaults(func=cmd_paper)
    p = sub.add_parser("derive", help="run a pre-registered reproduction")
    p.add_argument("analysis", choices=["metr", "epoch", "consistency", "review", "control", "audit2", "all"])
    p.set_defaults(func=cmd_derive)
    args = parser.parse_args(argv)
    log_path = setup_logging(args.command, ROOT / "logs", verbose=args.verbose)
    log.info("atlas %s (log: %s)", args.command, Path(log_path).relative_to(ROOT))
    try:
        return args.func(args)
    except ValueError as exc:
        log.error("%s", exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
