"""Reproducible digitization of scatter points from published figure images.

Global context: some sources (e.g. model-release blog posts) publish scaling results only as
figures. Protocol §4 allows such points with provenance "digitized" if the reading is reproducible.
A calibration file digitize/<source>/<figure>.yaml records the image URL and sha256, the pixel
bands where axis ticks and markers are, and the tick values. `uv run atlas digitize <file>` then:

1. downloads the image (never committed) and checks its sha256;
2. detects tick-mark centroids and markers (dark connected components) with scipy.ndimage
   (https://docs.scipy.org/doc/scipy/reference/ndimage.html);
3. maps pixels to data with a linear calibration (labelled ticks), or, for log axes whose ticks
   carry no numbers, with the decade length inferred from the standard minor-tick pattern
   (ticks at log10(2..9) inside each decade), giving x in decades relative to the first point;
4. writes the points, the raw pixel centroids and the calibration residuals back into the file.

`atlas build` reads the committed points offline through the `digitized` extractor.
"""

from __future__ import annotations

import hashlib
import io
import logging
import math
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import yaml
from PIL import Image
from scipy import ndimage

from atlas.fetch import DEFAULT_UA
from atlas.schema import Locator, Point
from atlas.yamlio import load_yaml

log = logging.getLogger(__name__)

LOG_MINOR = [math.log10(k) for k in range(2, 10)]  # minor tick offsets inside one decade


def load_image(url: str, sha256: str, cache: Path) -> np.ndarray:
    """Download (or reuse) the figure, check its hash, return grayscale on a white background."""
    if not cache.exists():
        response = httpx.get(url, headers={"User-Agent": DEFAULT_UA}, follow_redirects=True, timeout=60)
        response.raise_for_status()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(response.content)
    data = cache.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != sha256:
        raise ValueError(f"{cache}: sha256 {digest} differs from calibration {sha256}; the figure changed")
    return to_gray(Image.open(io.BytesIO(data)))


def to_gray(image: Image.Image) -> np.ndarray:
    """Composite transparency onto white (transparent pixels would otherwise read as black)."""
    rgba = image.convert("RGBA")
    white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    return np.asarray(Image.alpha_composite(white, rgba).convert("L")).astype(float)


def tick_centroids(gray: np.ndarray, band: list[int], axis: str, threshold: float = 150.0) -> list[float]:
    """Centroids (pixels) of tick marks inside band [x0, y0, x1, y1].

    axis="x": ticks are vertical marks, so darkness is summed over rows and split along columns.
    axis="y": ticks are horizontal marks, summed over columns and split along rows.
    """
    x0, y0, x1, y1 = band
    ink = 255.0 - gray[y0:y1, x0:x1]
    profile = ink.sum(axis=0) if axis == "x" else ink.sum(axis=1)
    labels, n = ndimage.label(profile > threshold)
    offset = x0 if axis == "x" else y0
    return [offset + float(ndimage.center_of_mass(profile * (labels == i))[0]) for i in range(1, n + 1)]


def markers(gray: np.ndarray, bbox: list[int], max_luma: float, min_area: int, max_area: int) -> list[tuple[float, float]]:
    """(x, y) centroids of dark blobs whose area lies in [min_area, max_area] inside bbox."""
    x0, y0, x1, y1 = bbox
    ink = 255.0 - gray[y0:y1, x0:x1]
    labels, n = ndimage.label(ink > (255.0 - max_luma))
    found = []
    for i in range(1, n + 1):
        blob = labels == i
        if min_area <= int(blob.sum()) <= max_area:
            cy, cx = ndimage.center_of_mass(ink * blob)
            found.append((x0 + float(cx), y0 + float(cy)))
    return sorted(found)


def linear_calibration(tick_px: list[float], tick_values: list[float]) -> tuple[float, float, float]:
    """Least-squares value = a*px + b through labelled ticks; returns (a, b, max residual in value units)."""
    a, b = np.polyfit(tick_px, tick_values, 1)
    residual = max(abs(a * p + b - v) for p, v in zip(tick_px, tick_values))
    return float(a), float(b), float(residual)


def decade_from_minor_ticks(tick_px: list[float]) -> tuple[float, float, float]:
    """Infer a log10 axis from unlabelled minor ticks (8 per decade, at log10 2..9).

    Fits px = origin + decade * (d + log10 k) over consecutive decades d. Returns (decade_px,
    origin_px of the first decade's "1", max residual in px). Raises if the ticks do not form
    complete groups of eight, i.e. if the standard log-tick assumption does not hold.
    """
    if len(tick_px) % 8 != 0 or not tick_px:
        raise ValueError(f"expected groups of 8 minor ticks per decade, got {len(tick_px)} ticks")
    positions = [d + LOG_MINOR[k] for d in range(len(tick_px) // 8) for k in range(8)]
    decade, origin = np.polyfit(positions, sorted(tick_px), 1)
    residual = max(abs(origin + decade * p - t) for p, t in zip(positions, sorted(tick_px)))
    return float(decade), float(origin), float(residual)


def digitize_panel(gray: np.ndarray, panel: dict[str, Any]) -> dict[str, Any]:
    """Digitize one panel; returns calibration diagnostics, raw pixels and data points."""
    yt = tick_centroids(gray, panel["y_axis"]["tick_band"], "y")
    if len(yt) != len(panel["y_axis"]["tick_values"]):
        raise ValueError(f"panel {panel['id']}: found {len(yt)} y ticks, expected {len(panel['y_axis']['tick_values'])}")
    ya, yb, y_res = linear_calibration(yt, panel["y_axis"]["tick_values"])
    xt = tick_centroids(gray, panel["x_axis"]["tick_band"], "x")
    mode = panel["x_axis"]["mode"]
    if mode == "log_minor_relative":
        decade_px, origin_px, x_res = decade_from_minor_ticks(xt)
        x_of = lambda px: (px - origin_px) / decade_px  # noqa: E731 (decades from the first "1")
        x_unit_px = decade_px
    elif mode == "linear":
        xa, xb, x_res = linear_calibration(xt, panel["x_axis"]["tick_values"])
        x_of = lambda px: xa * px + xb  # noqa: E731
        x_unit_px = 1.0 / abs(xa)
    else:
        raise ValueError(f"unknown x_axis mode {mode}")
    m = panel["markers"]
    found = markers(gray, panel["plot_bbox"], m["max_luma"], m["min_area"], m["max_area"])
    if "expected_count" in m and len(found) != m["expected_count"]:
        raise ValueError(f"panel {panel['id']}: found {len(found)} markers, expected {m['expected_count']}")
    err_px = float(panel.get("pixel_error", 3))
    xs = [x_of(px) for px, _ in found]
    x_first = xs[0] if mode == "log_minor_relative" else 0.0
    points = []
    for (px, py), x in zip(found, xs):
        y = ya * py + yb
        points.append({
            "x": round(x - x_first, 4),
            "y": round(y, 3),
            "y_err": [round(y - err_px * abs(ya), 3), round(y + err_px * abs(ya), 3)],
            "x_err": [round(x - x_first - err_px / x_unit_px, 4), round(x - x_first + err_px / x_unit_px, 4)],
            "px": [round(px, 2), round(py, 2)],
        })
    return {
        "y_ticks_px": [round(t, 2) for t in yt],
        "x_ticks_px": [round(t, 2) for t in xt],
        "y_calibration_max_residual": round(y_res, 4),
        "x_calibration_max_residual_px": round(x_res, 3),
        **({"decade_px": round(x_unit_px, 2)} if mode == "log_minor_relative" else {}),
        "points": points,
    }


def run(calibration_path: Path) -> dict[str, Any]:
    """Digitize every panel of a calibration file and write the results back into it."""
    spec = load_yaml(calibration_path)
    image = load_image(spec["image_url"], spec["sha256"], calibration_path.with_suffix(".png"))
    results = {panel["id"]: digitize_panel(image, panel) for panel in spec["panels"]}
    spec["results"] = results
    calibration_path.write_text(
        "# Calibration and results of `uv run atlas digitize`; results are generated, edit only the inputs.\n"
        + yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=120),
        encoding="utf-8",
        newline="\n",
    )
    for pid, r in results.items():
        log.info("%s/%s: %d points, y residual %.4f, x residual %.3f px", calibration_path.name, pid, len(r["points"]),
                 r["y_calibration_max_residual"], r["x_calibration_max_residual_px"])
    return results


def digitized_points(path: Path, options: dict[str, Any]) -> list[Point]:
    """Extractor for atlas.datasets: committed digitized points of one panel (offline)."""
    spec = load_yaml(path)
    panel = options["panel"]
    figure_ref = str(options.get("figure_ref", panel))
    out = []
    for i, p in enumerate(spec["results"][panel]["points"]):
        out.append(
            Point(
                x=p["x"],
                y=p["y"],
                x_err=tuple(p["x_err"]),
                y_err=tuple(p["y_err"]),
                label=f"point {i + 1}",
                provenance="digitized",
                locator=Locator(kind="figure", ref=figure_ref),
                digitize=str(path.as_posix()),
            )
        )
    return out
