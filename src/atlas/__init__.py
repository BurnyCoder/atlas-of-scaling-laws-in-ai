"""Atlas of Scaling Laws in AI: data pipeline package.

Global context: this package turns hand-curated source files (data/sources/*.yaml) into the
verified, machine-readable atlas that the website (web/) renders. The phases are wired together
in atlas.cli; each phase lives in its own module (schema, load, forms, fetch, verify, derive,
export, report).
"""

__version__ = "0.1.0"
