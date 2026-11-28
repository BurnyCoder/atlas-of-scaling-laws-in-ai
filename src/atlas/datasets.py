"""Extractors that turn committed third-party datasets into plotted points.

Global context: some laws in the atlas are trends measured on released data (METR time horizons,
Epoch AI training compute). Their points are not hand-copied into YAML; a law names a dataset file
and one of the extractor functions below (`Law.dataset`), and `atlas build` calls it. Each point
gets provenance "dataset" and a locator naming the exact record it came from.

Datasets (provenance, sha256 and licenses in data/external/README.md):
* METR `benchmark_results_1_1.yaml`, CC BY 4.0 (https://metr.org/time-horizons/);
* Epoch AI `notable_ai_models.csv` and `ml_hardware.csv`, CC BY 4.0 (https://epoch.ai/data/ai-models).
"""

from __future__ import annotations

import csv
import datetime as dt
from collections.abc import Callable
from pathlib import Path
from typing import Any

from atlas.schema import Locator, Point
from atlas.yamlio import load_yaml


def decimal_year(day: dt.date) -> float:
    """Calendar date as a fractional year, e.g. 2024-07-02 -> 2024.5 (day-of-year / days-in-year)."""
    start = dt.date(day.year, 1, 1)
    days_in_year = (dt.date(day.year + 1, 1, 1) - start).days
    return day.year + (day - start).days / days_in_year


def _to_date(value: Any) -> dt.date:
    return value if isinstance(value, dt.date) else dt.date.fromisoformat(str(value)[:10])


def metr_p50_horizons(path: Path, options: dict[str, Any]) -> list[Point]:
    """METR 50%-success time horizon (minutes) per model against its release date.

    options: sota_only (bool, default False). METR marks state-of-the-art models with is_sota: a
    model's p50 is at least the highest p50 among the models METR measured that were released
    earlier (generate_benchmark_results.py in https://github.com/METR/eval-analysis-public). Its trend
    fits recompute this flag inside each fit window (get_sota_agents in src/horizon/plot/bootstrap_ci.py).
    """
    data = load_yaml(path)
    points = []
    for model, record in data["results"].items():
        metrics = record["metrics"]
        p50 = metrics["p50_horizon_length"]
        sota = bool(metrics.get("is_sota"))
        if options.get("sota_only") and not sota:
            continue
        points.append(
            Point(
                x=round(decimal_year(_to_date(record["release_date"])), 4),
                y=p50["estimate"],
                y_err=(p50["ci_low"], p50["ci_high"]),
                label=model,
                series="state of the art among METR-measured models" if sota else "not state of the art among METR-measured models",
                provenance="dataset",
                locator=Locator(kind="dataset", ref=f"{path.name}: results.{model}.metrics.p50_horizon_length"),
            )
        )
    return sorted(points, key=lambda p: p.x)


def _float_or_none(text: str) -> float | None:
    try:
        return float(text) if text.strip() else None
    except ValueError:
        return None


def epoch_training_compute(path: Path, options: dict[str, Any]) -> list[Point]:
    """Training compute (FLOP) of Epoch AI's notable models against publication date.

    options: since (year, default 2010), domain (substring filter on the Domain column, optional),
    frontier_only (bool). Rows without a compute estimate are skipped.
    """
    since = int(options.get("since", 2010))
    domain = str(options.get("domain", ""))
    points = []
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            compute = _float_or_none(row.get("Training compute (FLOP)", ""))
            date_text = row.get("Publication date", "")
            if compute is None or not date_text:
                continue
            day = _to_date(date_text)
            if day.year < since or (domain and domain not in row.get("Domain", "")):
                continue
            frontier = row.get("Frontier model", "").strip().lower() in ("true", "yes", "1")
            if options.get("frontier_only") and not frontier:
                continue
            points.append(
                Point(
                    x=round(decimal_year(day), 4),
                    y=compute,
                    label=row["Model"],
                    series="frontier" if frontier else "notable",
                    provenance="dataset",
                    locator=Locator(kind="dataset", ref=f"{path.name}: Model = {row['Model']}"),
                )
            )
    return sorted(points, key=lambda p: p.x)


def _digitized(path: Path, options: dict[str, Any]) -> list[Point]:
    """Committed digitized points (see atlas.digitize); imported lazily to keep imports light."""
    from atlas.digitize import digitized_points

    return digitized_points(path, options)


EXTRACTORS: dict[str, Callable[[Path, dict[str, Any]], list[Point]]] = {
    "metr_p50_horizons": metr_p50_horizons,
    "epoch_training_compute": epoch_training_compute,
    "digitized": _digitized,
}
