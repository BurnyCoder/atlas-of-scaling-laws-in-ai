// Tools (#/tools, #/tools/<id>): cross-source comparisons computed from the curated constants.
// Global context: these views combine laws from several sources. Every line is derived only from
// verified constants or tabulated points, and the derivation is stated next to the chart.

import type { Data } from "plotly.js";
import type { Atlas } from "../data";
import { byline } from "../data";
import type { Law, SourceOut } from "../generated/types";
import { fmt } from "../lib/format";
import { chinchillaOptimum, grid, paramValues } from "../lib/lawModel";
import { baseLayout, draw } from "../lib/plot";
import { slotColor, token } from "../theme";
import { h } from "../ui/dom";
import { dataTable } from "../ui/parts";

interface ToolDef {
  id: string;
  title: string;
  description: string;
  render: (atlas: Atlas) => HTMLElement;
}

/** All Chinchilla-form laws in the atlas, with their source. */
function chinchillaLaws(atlas: Atlas): { source: SourceOut; law: Law }[] {
  return atlas.sources.flatMap((source) => source.laws.filter((law) => law.form === "chinchilla").map((law) => ({ source, law })));
}

function computeOptimal(atlas: Atlas): HTMLElement {
  const laws = chinchillaLaws(atlas).slice(0, 8);
  const chart = h("div", { class: "chart" });
  const tableBox = h("div");
  const cs = grid(1e18, 1e27, 160, "log");
  const out = h("output", {}, "");
  const input = h("input", { type: "range", min: 18, max: 27, step: 0.05, value: Math.log10(5.76e23), "aria-label": "Training compute (log10 FLOPs)" }) as HTMLInputElement;

  // Tabulated allocations (e.g. Chinchilla Table 3): tokens per parameter from the table's own N and D.
  const tabulated = atlas.sources.flatMap((source) => {
    const n = source.laws.find((l) => l.id.endsWith("-params") && l.points.length);
    const d = source.laws.find((l) => l.id.endsWith("-tokens") && l.points.length);
    if (!n || !d) return [];
    return [{ source, pts: n.points.map((p, i) => ({ C: p.x, ratio: d.points[i].y / p.y, label: p.label })) }];
  });

  const redraw = () => {
    const C = 10 ** Number(input.value);
    out.textContent = `${fmt(C)} FLOPs`;
    const traces: Data[] = laws.map(({ source, law }, i) => ({
      type: "scatter",
      mode: "lines",
      name: `${byline(source)} ${source.date.slice(0, 4)}: ${law.name}`,
      x: cs,
      y: cs.map((c) => chinchillaOptimum(paramValues(law), c).tokensPerParam),
      line: { color: slotColor(i + 1), width: 2 },
      hovertemplate: "C %{x:.3~s} FLOPs<br><b>%{y:.1f} tokens per parameter</b><extra>%{fullData.name}</extra>",
    }));
    for (const t of tabulated) {
      traces.push({
        type: "scatter",
        mode: "markers",
        name: `${byline(t.source)} ${t.source.date.slice(0, 4)}: tabulated allocation`,
        x: t.pts.map((p) => p.C),
        y: t.pts.map((p) => p.ratio),
        text: t.pts.map((p) => p.label),
        marker: { symbol: "circle", size: 10, color: token("--ink-2"), line: { color: token("--surface"), width: 1.5 } },
        hovertemplate: "%{text} model<br>C %{x:.3~s} FLOPs<br><b>%{y:.1f} tokens per parameter</b> (from the table)<extra></extra>",
      });
    }
    void draw(
      chart,
      traces,
      baseLayout({
        height: 440,
        xaxis: { type: "log", title: { text: "Training compute (FLOPs)" } },
        yaxis: { type: "log", title: { text: "Compute-optimal tokens per parameter" } },
        shapes: [{ type: "line", xref: "x", yref: "paper", x0: C, x1: C, y0: 0, y1: 1, line: { color: token("--axis"), width: 1 } }],
      }),
    );
    tableBox.replaceChildren(
      dataTable(
        ["Fit", "Optimal parameters", "Optimal tokens", "Tokens per parameter", "Predicted loss"],
        laws.map(({ source, law }) => {
          const o = chinchillaOptimum(paramValues(law), C);
          return [`${byline(source)} ${source.date.slice(0, 4)}: ${law.name}`, fmt(o.N, 3), fmt(o.D, 3), o.tokensPerParam.toFixed(1), o.loss.toFixed(3)];
        }),
        "compute-optimal-allocation.csv",
      ),
    );
  };
  input.addEventListener("input", redraw);
  requestAnimationFrame(redraw);
  return h(
    "div",
    {},
    h("p", {}, "For a loss L = E + A/N^α + B/D^β and a budget C = 6ND, the loss-minimizing split has a closed form (Hoffmann et al. 2022, Eq. 4). Each line applies it to one published set of constants. Markers are allocations tabulated directly in a source."),
    h("label", { class: "slider" }, h("span", {}, "Training budget"), input, out),
    chart,
    h("p", { class: "small muted" }, "The optimal split depends strongly on the fitted exponents. Fits that agree inside their data can disagree by a large factor once extrapolated, and the original Chinchilla parametric fit is disputed (see Disagreements)."),
    tableBox,
  );
}

export const TOOLS: ToolDef[] = [
  {
    id: "compute-optimal",
    title: "Compute-optimal allocation",
    description: "How many training tokens per parameter each published loss fit recommends at a given compute budget, with a calculator.",
    render: computeOptimal,
  },
];

export function toolsView(atlas: Atlas, id?: string): HTMLElement {
  const tool = TOOLS.find((t) => t.id === id);
  if (tool) return h("div", {}, h("p", { class: "small" }, h("a", { href: "#/tools" }, "← Tools")), h("h1", {}, tool.title), tool.render(atlas));
  return h(
    "div",
    {},
    h("h1", {}, "Tools"),
    h("p", { class: "lede" }, "Interactive comparisons across sources, computed from the verified constants."),
    h("div", { class: "grid cols-3" }, TOOLS.map((t) => h("a", { class: "card link-card", href: `#/tools/${t.id}`, style: "text-decoration:none" }, h("h3", {}, t.title), h("p", { class: "small" }, t.description)))),
  );
}
