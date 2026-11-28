"""Tests for figure digitization (atlas.digitize) on a synthetic figure with known ground truth.

Global context: digitized points are only trustworthy if the procedure recovers known values. We
draw a figure with PIL (linear labelled y axis, unlabelled log x axis with standard minor ticks,
round markers at known coordinates) and check that the digitizer recovers them.
"""

import math

import numpy as np
import pytest
from PIL import Image, ImageDraw

from atlas.digitize import decade_from_minor_ticks, digitize_panel, to_gray

ORIGIN_X, DECADE_PX = 100.0, 200.0  # pixel of the first decade's "1" and pixels per decade
Y0_PX, Y100_PX = 500, 100  # pixel rows of y = 0 and y = 100


def _figure(points):
    img = Image.new("RGBA", (700, 560), (0, 0, 0, 0))  # transparent background, like many PNG charts
    d = ImageDraw.Draw(img)
    d.line([(60, Y0_PX), (650, Y0_PX)], fill="black", width=2)
    for value in range(0, 101, 20):  # labelled y ticks
        y = Y0_PX + (Y100_PX - Y0_PX) * value / 100
        d.line([(48, y), (58, y)], fill="black", width=2)
    for decade in range(2):  # unlabelled minor ticks at log10(2..9)
        for k in range(2, 10):
            x = ORIGIN_X + DECADE_PX * (decade + math.log10(k))
            d.line([(x, Y0_PX + 3), (x, Y0_PX + 8)], fill="black", width=2)
    for log_x, y in points:
        cx = ORIGIN_X + DECADE_PX * log_x
        cy = Y0_PX + (Y100_PX - Y0_PX) * y / 100
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill="black")
    return to_gray(img)


PANEL = {
    "id": "synthetic",
    "plot_bbox": [65, 60, 650, Y0_PX - 3],
    "markers": {"max_luma": 127, "min_area": 40, "max_area": 400},
    "y_axis": {"tick_band": [44, 80, 59, Y0_PX + 6], "tick_values": [100, 80, 60, 40, 20, 0]},
    "x_axis": {"tick_band": [62, Y0_PX + 3, 650, Y0_PX + 8], "mode": "log_minor_relative"},
    "pixel_error": 3,
}


def test_decade_inference_from_minor_ticks():
    ticks = [ORIGIN_X + DECADE_PX * (d + math.log10(k)) for d in range(2) for k in range(2, 10)]
    decade, origin, residual = decade_from_minor_ticks(ticks)
    assert decade == pytest.approx(DECADE_PX) and origin == pytest.approx(ORIGIN_X) and residual < 1e-6


def test_decade_inference_rejects_non_log_ticks():
    with pytest.raises(ValueError):
        decade_from_minor_ticks([10.0, 20.0, 30.0])


def test_synthetic_figure_is_recovered():
    truth = [(0.2, 30.0), (0.9, 45.0), (1.5, 70.0)]
    result = digitize_panel(_figure(truth), PANEL)
    pts = result["points"]
    assert len(pts) == 3
    # x is reported in decades relative to the first point.
    np.testing.assert_allclose([p["x"] for p in pts], [0.0, 0.7, 1.3], atol=0.02)
    np.testing.assert_allclose([p["y"] for p in pts], [30.0, 45.0, 70.0], atol=0.6)
    assert result["x_calibration_max_residual_px"] < 2.0
