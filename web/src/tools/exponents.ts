// Exponent atlas and RL-curve map: cross-source views of fitted constants.
// Global context: exponents from different setups are not commensurable (different data, tokenizers,
// parameter counts, losses), so they are never pooled. They are shown in separate small multiples,
// one per (kind of exponent, resource, and for growth exponents the quantity that grows), with the
// reported uncertainty, so readers can compare like with like. The kind is declared per form in
// data/forms.yaml (exponent_kind; review C3), never guessed here. The RL map places every saturating-sigmoid law by asymptote and midpoint compute.

import type { Data } from "plotly.js";
import type { Atlas } from "../data";
import { byline, sourceSlot } from "../data";
import { FORMS } from "../generated/forms";
import type { Law, SourceOut } from "../generated/types";
import { fmt } from "../lib/format";
import { baseLayout, draw } from "../lib/plot";
import { slotColor, token } from "../theme";
import { escapeHtml, h } from "../ui/dom";
import { dataTable } from "../ui/parts";

type ExponentKind = "decay_reducible" | "decay_total" | "growth" | "inner";

/** Panel heading, axis title and short label for each declared kind of exponent. */
const KIND_TEXT: Record<ExponentKind, { title: (resource: string, quantity: string) => string; axis: string; label: string }> = {
  decay_reducible: { title: (r, q) => `How fast ${q || "loss"} above its fitted floor falls with ${r}`, axis: "Exponent α (loss − floor ∝ resource^−α)", label: "loss decay, reducible part" },
  decay_total: { title: (r, q) => `How fast ${q || "loss"} falls with ${r} (no fitted floor)`, axis: "Exponent α (loss ∝ resource^−α)", label: "loss decay, total loss" },
  growth: { title: (r, q) => `How ${q} scales with ${r}`, axis: "Exponent a (quantity ∝ resource^a)", label: "scaling of a quantity" },
  inner: { title: (r) => `Exponents of ${r} inside composite forms`, axis: "Exponent inside a composite form (see each law's equation)", label: "inside a composite form" },
};

interface ExponentRow {
  source: SourceOut;
  law: Law;
  param: string;
  value: number;
  lo: number | null;
  hi: number | null;
  kind: ExponentKind;
  resource: string; // unit of the input the exponent applies to
  quantity: string; // for growth exponents, the quantity that scales (the law's y axis); for decay, "" (a loss) or "perplexity"
}

/**
 * The quantity a panel is about. Growth panels are keyed by the y unit, or by the y label when the
 * unit is only "relative to reference" (which would otherwise pool optimal parameters, optimal data
 * and ratios). Decay panels pool losses in any unit (a unit change leaves the exponent unchanged), but
 * not perplexity, whose reducible part is a different quantity from the loss's.
 */
function panelQuantity(kind: ExponentKind, law: Law): string {
  if (kind === "growth") {
    const q = law.y.unit && !law.y.unit.startsWith("relative") ? law.y.unit : law.y.label;
    return /^[A-Z][a-z]/.test(q) ? q.charAt(0).toLowerCase() + q.slice(1) : q; // keep acronyms (FLOPs, FID)
  }
  return law.y.unit === "perplexity" ? "perplexity" : "";
}

/** Every exponent in the atlas, with the unit of the resource it scales. */
export function exponentRows(atlas: Atlas): ExponentRow[] {
  const rows: ExponentRow[] = [];
  for (const source of atlas.sources) {
    for (const law of source.laws) {
      const form = law.form ? FORMS[law.form] : undefined;
      if (!form || !form.exponentKind) continue;
      const kind = form.exponentKind;
      for (const [param, input] of Object.entries(form.exponents)) {
        const p = law.params[param];
        if (!p) continue;
        const axis = law.x.symbol === input ? law.x : law.other_inputs[input];
        const lo = p.ci ? p.ci[0] : p.se !== null ? p.value - 1.96 * p.se : null;
        const hi = p.ci ? p.ci[1] : p.se !== null ? p.value + 1.96 * p.se : null;
        const quantity = panelQuantity(kind, law);
        rows.push({ source, law, param, value: p.value, lo, hi, kind, resource: axis?.unit || axis?.label || input, quantity });
      }
    }
  }
  return rows;
}

export function exponentAtlasTool(atlas: Atlas): HTMLElement {
  const rows = exponentRows(atlas);
  const panels = new Map<string, ExponentRow[]>();
  for (const r of rows) {
    const key = `${r.kind}|${r.resource}|${r.quantity}`;
    if (!panels.has(key)) panels.set(key, []);
    panels.get(key)!.push(r);
  }
  const charts = [...panels.entries()]
    .sort((a, b) => b[1].length - a[1].length)
    .map(([key, list]) => {
      const [kind, resource, quantity] = key.split("|") as [ExponentKind, string, string];
      const text = KIND_TEXT[kind];
      const el = h("div", { class: "chart small" });
      const labels = list.map((r) => `${byline(r.source)} ${r.source.date.slice(0, 4)} · ${r.law.name} · ${r.param}`);
      const traces: Data[] = [
        {
          type: "scatter",
          mode: "markers",
          x: list.map((r) => r.value),
          y: labels,
          marker: { size: 10, color: list.map((r) => slotColor(sourceSlot(atlas, r.source))), line: { color: token("--surface"), width: 1.5 } },
          error_x: { type: "data", symmetric: false, array: list.map((r) => (r.hi !== null ? r.hi - r.value : 0)), arrayminus: list.map((r) => (r.lo !== null ? r.value - r.lo : 0)), color: token("--ink-2"), thickness: 1, width: 3 },
          customdata: list.map((r) => [escapeHtml(r.source.id), escapeHtml(r.law.setup.metric)]),
          hovertemplate: "<b>%{x:.4g}</b><br>%{y}<br>metric: %{customdata[1]}<extra></extra>",
        },
      ];
      requestAnimationFrame(() => void draw(el, traces, baseLayout({ height: 90 + 34 * list.length, margin: { l: 20, r: 20, t: 10, b: 50 }, showlegend: false, xaxis: { title: { text: text.axis } }, yaxis: { automargin: true, tickfont: { size: 11, color: token("--ink-2") } } })));
      return h("section", { class: "card" }, h("h3", {}, text.title(resource, quantity)), h("p", { class: "small muted" }, `${list.length} exponents. Error bars: reported confidence interval, or ±1.96 standard errors.`), el);
    });
  return h(
    "div",
    {},
    h("p", {}, "Every exponent in the atlas, one panel per kind of exponent and resource. Loss-decay exponents fitted above an irreducible floor (Chinchilla-type) are kept apart from those fitted without a floor (Kaplan-type), because the two exponents describe different quantities; fits of perplexity rather than loss get their own panels. Exponents of other quantities (optimal model size, optimal data, ratios, test-time compute) get one panel per quantity. Exponents come from different datasets, tokenizers, parameter definitions and losses, so the panels are for orientation; they are never averaged."),
    charts.length ? charts : h("p", { class: "muted" }, "No exponents yet."),
    dataTable(
      ["Source", "Law", "Exponent", "Value", "Interval", "Kind", "Resource", "Quantity", "Metric"],
      rows.map((r) => [r.source.id, r.law.name, r.param, r.value, r.lo !== null ? `${fmt(r.lo)} – ${fmt(r.hi ?? NaN)}` : "", KIND_TEXT[r.kind].label, r.resource, r.quantity, r.law.setup.metric]),
      "exponents.csv",
    ),
  );
}

export function rlMapTool(atlas: Atlas): HTMLElement {
  const items = atlas.sources.flatMap((source) => source.laws.filter((l) => l.form === "sigmoid_saturating").map((law) => ({ source, law })));
  const el = h("div", { class: "chart" });
  const margin = atlas.sources.flatMap((s) => s.laws).find((l) => "A_error_margin" in l.stats)?.stats["A_error_margin"]?.value ?? 0;
  const traces: Data[] = [
    {
      type: "scatter",
      mode: "text+markers",
      x: items.map((i) => i.law.params.C_mid.value),
      y: items.map((i) => i.law.params.A.value),
      text: items.map((i) => i.law.name.replace(/^ScaleRL ?/, "") || "reference"),
      // Alternate label positions to reduce overlap in dense clusters.
      // Plotly accepts per-point positions (arrayOk); @types/plotly.js only types the scalar.
      textposition: items.map((_, i) => (i % 2 ? "bottom center" : "top center")) as unknown as "top center",
      textfont: { size: 11, color: token("--ink-2") },
      marker: { size: items.map((i) => 6 + 4 * i.law.params.B.value), color: items.map((i) => slotColor(sourceSlot(atlas, i.source))), line: { color: token("--surface"), width: 1.5 } },
      error_y: margin ? { type: "constant", value: margin, color: token("--muted"), thickness: 1, width: 3 } : undefined,
      customdata: items.map((i) => [escapeHtml(i.law.name), i.law.params.B.value]),
      hovertemplate: "<b>%{customdata[0]}</b><br>asymptote A %{y:.3f}<br>midpoint C_mid %{x:,.0f}<br>exponent B %{customdata[1]:.2f}<extra></extra>",
    },
  ];
  requestAnimationFrame(() => void draw(el, traces, baseLayout({ height: 480, showlegend: false, xaxis: { type: "log", tickformat: "~s", title: { text: "Compute at half the gain, C_mid (GPU-hours)" } }, yaxis: { title: { text: "Asymptotic pass rate A" } } })));
  return h(
    "div",
    {},
    h("p", {}, "Each marker is one fitted RL compute curve. Up means a higher ceiling (asymptote A); left means the gain arrives with less compute (smaller midpoint C_mid); larger markers have a steeper curve (exponent B). The paper argues that some design choices raise the ceiling while others only change efficiency."),
    el,
    margin ? h("p", { class: "small muted" }, `Vertical bars: the paper's stated error margin on A (±${margin}), estimated from repeated runs.`) : null,
  );
}
