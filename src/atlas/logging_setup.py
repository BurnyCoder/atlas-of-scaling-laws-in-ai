"""Timestamped logging to logs/ and the terminal.

Global context: every `atlas` command logs what it fetched, verified and wrote, with timestamps,
to logs/atlas_<UTC timestamp>_<command>.log (gitignored) and to stderr, so a run can be audited
afterwards. Python logging cookbook: https://docs.python.org/3/howto/logging-cookbook.html
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"


def setup_logging(command: str, log_dir: Path = Path("logs"), verbose: bool = False) -> Path:
    """Configure root logging once per process; return the log file path."""
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / f"atlas_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{command}.log"
    file_handler = logging.FileHandler(path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    logging.basicConfig(level=logging.DEBUG, format=FORMAT, handlers=[file_handler, console], force=True)
    logging.Formatter.converter = time.gmtime  # timestamps in UTC, matching verdict timestamps
    for noisy in ("httpx", "httpcore", "pdfminer", "PIL"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    return path
