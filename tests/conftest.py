"""Shared pytest fixtures.

Global context: many tests need a small but complete, valid source record. `make_source` builds
one as a plain dict (the shape of a data/sources/*.yaml file) so each test can mutate one field and
check that validation catches exactly that problem.
"""

import copy
from pathlib import Path

import pytest

from atlas.forms import load_forms

ROOT = Path(__file__).resolve().parents[1]

_BASE = {
    "id": "toy2024",
    "title": "A Toy Scaling Law",
    "authors": ["Ada Lovelace"],
    "org": "Analytical Engines Ltd",
    "date": "2024-01-02",
    "type": "paper",
    "url": "https://arxiv.org/abs/2401.00001",
    "arxiv_id": "2401.00001",
    "arxiv_version": 1,
    "accessed": "2026-11-28",
    "license": "arXiv-nonexclusive",
    "tier": "featured",
    "categories": ["pretraining"],
    "claim_strength": "law",
    "quotes": [{"text": "loss falls as a power law in model size", "locator": {"kind": "abstract"}}],
    "laws": [
        {
            "id": "loss-n-d",
            "name": "Toy Chinchilla loss",
            "summary": "Loss falls with parameters and tokens and approaches a floor.",
            "form": "chinchilla",
            "params": {
                "E": {"value": 1.69, "locator": {"kind": "equation", "ref": "Eq. 10"}},
                "A": {"value": 406.4, "locator": {"kind": "equation", "ref": "Eq. 10"}},
                "B": {"value": 410.7, "locator": {"kind": "equation", "ref": "Eq. 10"}},
                "alpha": {"value": 0.34, "locator": {"kind": "equation", "ref": "Eq. 10"}},
                "beta": {"value": 0.28, "locator": {"kind": "equation", "ref": "Eq. 10"}},
            },
            "x": {"label": "Parameters", "symbol": "N", "unit": "parameters", "fit_range": [7.0e7, 1.6e10]},
            "y": {"label": "Loss", "unit": "nats/token", "scale": "linear"},
            "other_inputs": {"D": {"label": "Training tokens", "unit": "tokens", "default": 1.4e12}},
            "setup": {"metric": "validation loss", "metric_unit": "nats/token", "param_def": "total", "loss_kind": "total"},
        }
    ],
    "explain": {
        "layman": "Bigger models trained on more text make fewer mistakes, with diminishing returns.",
        "expert": "The reducible loss terms have exponents {{loss-n-d.alpha}} and {{loss-n-d.beta}}.",
    },
}


@pytest.fixture
def make_source():
    """Return a factory producing a fresh deep copy of a valid source dict."""
    return lambda: copy.deepcopy(_BASE)


@pytest.fixture(scope="session")
def forms():
    return load_forms(ROOT / "data" / "forms.yaml")
