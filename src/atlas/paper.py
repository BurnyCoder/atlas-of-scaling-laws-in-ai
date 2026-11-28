"""Build the survey paper (reports/paper.pdf) from reports/paper/paper.md.

Global context: the paper's numbers and tables come from generated blocks (atlas.report), its
figures are the site's own charts exported by atlas.figures, and its bibliography is generated from
the verified source metadata (every source's BibTeX) so citations cannot drift from the data.
Pandoc renders Markdown with citeproc to PDF through Typst (https://pandoc.org/MANUAL.html#creating-a-pdf).
"""

from __future__ import annotations

import logging
import shutil
import subprocess

from atlas import report
from atlas.export import build_export
from atlas.load import ROOT, load_all
from atlas.verify import load_verdicts

log = logging.getLogger(__name__)

PAPER_DIR = ROOT / "reports" / "paper"
SOURCE = PAPER_DIR / "paper.md"
BIB = PAPER_DIR / "references.bib"
OUT = ROOT / "reports" / "paper.pdf"
EXTRA_BIB = PAPER_DIR / "extra.bib"  # references that are not atlas sources (methods, guides)


def write_bibliography() -> int:
    """references.bib = BibTeX of every atlas source + hand-checked extra references."""
    export = build_export(load_all(), load_verdicts(ROOT / "results" / "verification.json"))
    entries = [s.bibtex for s in export.sources]
    if EXTRA_BIB.exists():
        entries.append(EXTRA_BIB.read_text(encoding="utf-8"))
    BIB.write_text("\n\n".join(entries) + "\n", encoding="utf-8", newline="\n")
    return len(export.sources)


def run() -> int:
    """Refresh generated blocks and bibliography, then render the PDF with pandoc + typst."""
    report.update_file(SOURCE)
    n = write_bibliography()
    pandoc = shutil.which("pandoc")
    if not pandoc:
        log.error("pandoc not found; install it from https://pandoc.org/installing.html")
        return 1
    cmd = [pandoc, SOURCE.name, "--citeproc", f"--bibliography={BIB.name}", "--pdf-engine=typst", "-V", "papersize=a4", "-V", "fontsize=10pt", "-o", str(OUT)]
    result = subprocess.run(cmd, cwd=PAPER_DIR, capture_output=True, text=True)
    if result.returncode != 0:
        log.error("pandoc failed:\n%s", result.stderr[-4000:])
        return result.returncode
    log.info("wrote %s (%d references from atlas sources)", OUT.relative_to(ROOT), n)
    return 0
