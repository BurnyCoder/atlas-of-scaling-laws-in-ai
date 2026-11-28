"""Command-line entry point: `uv run atlas <command>`.

Global context: this is the one wrapper that wires the pipeline phases together.
* build:   load + validate (atlas.load) -> generate forms and types -> export (atlas.export).
           With --strict, every quote, constant and tabulated point must also have a passing
           verdict. CI runs `build --strict` offline.
* verify:  fetch sources and write verdicts to results/verification.json (network).
* digitize: re-read figure points from calibration files (downloads the image, checks sha256).
* meta:    print arXiv metadata for an id (title, authors, v1 date, latest version, license),
           as an aid when curating a new source.
* derive:  the pre-registered reproductions (A1 METR, A2 Epoch), see atlas.derive.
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
    for path in write_export(atlas, verdicts):
        log.info("wrote %s", path.relative_to(ROOT))
    log.info("built atlas: %d sources, %d forms", len(atlas.sources), len(atlas.forms))
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    from atlas.fetch import Fetcher
    from atlas.verify import load_verdicts, save_verdicts, verify_source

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
    save_verdicts(VERDICTS, verdicts, problems)
    log.info("verification: %d failing items, %d metadata problems -> %s", n_fail, len(problems), VERDICTS.relative_to(ROOT))
    return 1 if (n_fail or problems) else 0


def cmd_meta(args: argparse.Namespace) -> int:
    from atlas.fetch import Fetcher

    print(json.dumps(Fetcher().arxiv_meta(args.arxiv_id, refresh=args.refresh), indent=2, ensure_ascii=False))
    return 0


def cmd_digitize(args: argparse.Namespace) -> int:
    from atlas.digitize import run

    for path in args.files:
        run(Path(path))
    return 0


def cmd_derive(args: argparse.Namespace) -> int:
    from atlas import derive

    return derive.run(args.analysis)


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, set up logging and run one command."""
    from atlas.logging_setup import setup_logging

    parser = argparse.ArgumentParser(prog="atlas", description=__doc__.splitlines()[0])
    parser.add_argument("-v", "--verbose", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("build", help="validate data and export the website data")
    p.add_argument("--strict", action="store_true", help="fail if any item lacks a passing verdict")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("verify", help="fetch sources and verify quotes, constants and metadata")
    p.add_argument("--source", nargs="*", help="only these source ids")
    p.set_defaults(func=cmd_verify)
    p = sub.add_parser("meta", help="print arXiv metadata for an id")
    p.add_argument("arxiv_id")
    p.add_argument("--refresh", action="store_true")
    p.set_defaults(func=cmd_meta)
    p = sub.add_parser("digitize", help="digitize figure points from calibration files (network)")
    p.add_argument("files", nargs="+", help="digitize/<source>/<figure>.yaml files")
    p.set_defaults(func=cmd_digitize)
    p = sub.add_parser("derive", help="run a pre-registered reproduction")
    p.add_argument("analysis", choices=["metr", "epoch", "all"])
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
