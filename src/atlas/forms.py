"""Functional-form registry: one sympy definition per law shape, many generated artifacts.

Global context: every curve on the site is evaluated from a form in data/forms.yaml with
constants from a source file. To avoid the displayed equation and the evaluated code drifting
apart, both are generated here from the same expression string:

* LaTeX from the *unevaluated* sympy expression, so terms keep the order written in the paper
  (sympy.latex with order="none", https://docs.sympy.org/latest/modules/printing.html#sympy.printing.latex.latex);
* JavaScript from the *evaluated* expression with sympy's JS code printer
  (https://docs.sympy.org/latest/modules/printing.html#module-sympy.printing.jscode);
* a Python callable with sympy.lambdify (https://docs.sympy.org/latest/modules/utilities/lambdify.html),
  used for golden values that vitest compares against the generated TypeScript.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import sympy as sp
from atlas.yamlio import load_yaml
from sympy.parsing.sympy_parser import parse_expr
from sympy.printing.jscode import jscode


@dataclass
class Form:
    """One functional form: its symbols, expressions and generated representations."""

    id: str
    name: str
    description: str
    inputs: list[str]
    params: list[str]
    output: str
    expr_text: str
    expr: sp.Expr  # evaluated expression (canonical, used for code generation)
    latex: str  # LaTeX in written order
    js: str  # JavaScript expression body
    example: dict[str, dict[str, float]] = field(default_factory=dict)
    exponents: dict[str, str] = field(default_factory=dict)  # exponent param -> input it scales
    exponent_kind: str = ""  # one of EXPONENT_KINDS when exponents is non-empty
    _fn: Callable[..., Any] | None = None

    def evaluate(self, values: dict[str, float]) -> float:
        """Evaluate the form at `values` (a mapping from every input and param to a number)."""
        assert self._fn is not None
        args = [values[name] for name in self.inputs + self.params]
        return float(self._fn(*args))


# What an exponent means, declared per form so the exponent atlas never mixes unlike quantities
# (review C3): a loss that falls as resource^-exponent above a fitted floor (reducible loss), a loss
# that falls with no floor (total loss), a quantity that grows as resource^exponent (sign as fitted),
# or an exponent nested inside a further transform, which is not comparable with direct exponents.
EXPONENT_KINDS = {
    "decay_reducible": "Loss above a fitted floor falls as resource^-exponent",
    "decay_total": "Loss with no fitted floor falls as resource^-exponent",
    "growth": "Quantity scales as resource^exponent (sign as fitted)",
    "inner": "Exponent inside a composite form; not comparable with direct exponents",
}


def _symbol_table(inputs: list[str], params: list[str]) -> dict[str, sp.Symbol]:
    """Explicit symbols for every name, so sympy never substitutes its own E, N, beta, gamma, ...

    Inputs (resources such as parameters, tokens, compute, time) are declared positive; fitted
    constants are only declared real because some published constants are negative.
    """
    table = {name: sp.Symbol(name, positive=True) for name in inputs}
    table.update({name: sp.Symbol(name, real=True) for name in params})
    return table


def _build_form(form_id: str, spec: dict[str, Any]) -> Form:
    """Parse one YAML entry into a Form with LaTeX, JS and a Python callable."""
    inputs, params = list(spec["inputs"]), list(spec["params"])
    symbols = _symbol_table(inputs, params)
    expr_text = spec["expr"]
    evaluated = parse_expr(expr_text, local_dict=symbols)
    unevaluated = parse_expr(expr_text, local_dict=symbols, evaluate=False)
    # Display names: subscripts and Greek letters, e.g. C_mid -> C_{\mathrm{mid}}.
    symbol_names = {symbols[k]: v for k, v in (spec.get("latex_names") or {}).items()}
    latex = sp.latex(unevaluated, order="none", symbol_names=symbol_names)
    form = Form(
        id=form_id,
        name=spec["name"],
        description=spec["description"],
        inputs=inputs,
        params=params,
        output=spec["output"],
        expr_text=expr_text,
        expr=evaluated,
        latex=latex,
        js=jscode(evaluated),
        example=spec.get("example") or {},
        exponents=dict(spec.get("exponents") or {}),
        exponent_kind=spec.get("exponent_kind", ""),
    )
    bad = {k: v for k, v in form.exponents.items() if k not in params or v not in inputs}
    if bad:
        raise ValueError(f"form {form_id}: exponents {bad} must map params to inputs")
    if form.exponents and form.exponent_kind not in EXPONENT_KINDS:
        raise ValueError(f"form {form_id}: exponent_kind must be one of {sorted(EXPONENT_KINDS)}")
    ordered = [symbols[n] for n in inputs + params]
    form._fn = sp.lambdify(ordered, evaluated, modules="math")
    return form


def load_forms(path: Path) -> dict[str, Form]:
    """Load data/forms.yaml plus any data/forms.d/*.yaml next to it into Form objects keyed by id.

    Extra files let curation batches add forms without editing a shared file; ids must be unique.
    """
    raw = dict(load_yaml(path))
    for extra in sorted((path.parent / "forms.d").glob("*.yaml")):
        for form_id, spec in (load_yaml(extra) or {}).items():
            if form_id in raw:
                raise ValueError(f"{extra.name}: form id '{form_id}' already defined")
            raw[form_id] = spec
    return {form_id: _build_form(form_id, spec) for form_id, spec in raw.items()}


def golden_values(forms: dict[str, Form]) -> dict[str, dict[str, Any]]:
    """Evaluate each form at its example vector; vitest checks the generated TS against these."""
    out: dict[str, dict[str, Any]] = {}
    for form in forms.values():
        values = {**form.example["inputs"], **form.example["params"]}
        out[form.id] = {"values": values, "value": form.evaluate(values)}
    return out


def generate_ts(forms: dict[str, Form]) -> str:
    """Render web/src/generated/forms.ts: one evaluator per form plus its metadata and LaTeX."""
    lines = [
        "// AUTO-GENERATED by `uv run atlas build` from data/forms.yaml with sympy. Do not edit by hand.",
        "// Each evaluator and its LaTeX come from the same sympy expression (see src/atlas/forms.py).",
        "",
        "export interface FormDef {",
        "  id: string;",
        "  name: string;",
        "  description: string;",
        "  inputs: readonly string[];",
        "  params: readonly string[];",
        "  output: string;",
        "  latex: string;",
        "  exponents: Readonly<Record<string, string>>;",
        '  exponentKind: "" | "decay_reducible" | "decay_total" | "growth" | "inner";',
        "  f: (v: Record<string, number>) => number;",
        "}",
        "",
        "export const FORMS: Record<string, FormDef> = {",
    ]
    for form in forms.values():
        names = ", ".join(form.inputs + form.params)
        lines += [
            f"  {form.id}: {{",
            f"    id: {json.dumps(form.id)},",
            f"    name: {json.dumps(form.name)},",
            f"    description: {json.dumps(form.description)},",
            f"    inputs: {json.dumps(form.inputs)},",
            f"    params: {json.dumps(form.params)},",
            f"    output: {json.dumps(form.output)},",
            f"    latex: {json.dumps(form.latex)},",
            f"    exponents: {json.dumps(form.exponents)},",
            f"    exponentKind: {json.dumps(form.exponent_kind)},",
            f"    f: (v: Record<string, number>): number => {{",
            f"      const {{ {names} }} = v;",
            f"      return {form.js};",
            "    },",
            "  },",
        ]
    lines += ["};", ""]
    return "\n".join(lines)


def write_generated(forms: dict[str, Form], out_dir: Path) -> list[Path]:
    """Write forms.ts and forms.golden.json into `out_dir` (web/src/generated)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ts_path = out_dir / "forms.ts"
    golden_path = out_dir / "forms.golden.json"
    ts_path.write_text(generate_ts(forms), encoding="utf-8", newline="\n")
    golden_path.write_text(json.dumps(golden_values(forms), indent=2) + "\n", encoding="utf-8", newline="\n")
    return [ts_path, golden_path]
