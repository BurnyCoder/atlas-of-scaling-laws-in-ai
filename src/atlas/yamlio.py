"""YAML loading with YAML 1.2 float syntax.

Global context: every data file in the atlas (data/forms.yaml, data/sources/*.yaml) is YAML, and
scaling-law constants are written in scientific notation such as 8.8e13. PyYAML implements YAML
1.1, whose float pattern requires a sign in the exponent ("8.8e+13"), so plain safe_load returns
"8.8e13" as a *string*, a silent data bug (https://github.com/yaml/pyyaml/issues/173).
This loader extends SafeLoader (no arbitrary object construction) with the YAML 1.2 core-schema
float pattern (https://yaml.org/spec/1.2.2/#10214-floating-point).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


class _Yaml12FloatLoader(yaml.SafeLoader):
    """SafeLoader that also resolves YAML 1.2 floats like 1e9, 1.0e9, .5, -2.5E-3."""


_FLOAT_12 = re.compile(
    r"""^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?
        |[-+]?\.(?:inf|Inf|INF)
        |\.(?:nan|NaN|NAN))$""",
    re.X,
)

# Register the resolver for every first character a YAML 1.2 float can start with.
_Yaml12FloatLoader.add_implicit_resolver("tag:yaml.org,2002:float", _FLOAT_12, list("-+0123456789."))


def _construct_float_or_int(loader: yaml.SafeLoader, node: yaml.ScalarNode) -> Any:
    """Keep integers as int (e.g. a year or a count) and everything else matching as float."""
    text = loader.construct_scalar(node)
    if re.fullmatch(r"[-+]?[0-9]+", text):
        return int(text)
    return loader.construct_yaml_float(node)


_Yaml12FloatLoader.add_constructor("tag:yaml.org,2002:float", _construct_float_or_int)


def load_yaml(path: Path) -> Any:
    """Safely load a YAML file with YAML 1.2 float semantics."""
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Yaml12FloatLoader)  # noqa: S506 (SafeLoader subclass)


def loads_yaml(text: str) -> Any:
    """Safely load YAML from a string with YAML 1.2 float semantics."""
    return yaml.load(text, Loader=_Yaml12FloatLoader)  # noqa: S506 (SafeLoader subclass)
