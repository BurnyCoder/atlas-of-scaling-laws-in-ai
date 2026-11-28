// Compute-optimal allocation tool: tokens per parameter recommended by each published loss fit.
// Global context: for L = E + A/N^alpha + B/D^beta and C = 6ND the optimum has a closed form
// (Hoffmann et al. 2022, Eq. 4; implemented in lib/lawModel.ts). Lines use only verified constants;
// markers are allocations tabulated directly in a source. A line is solid only where the optimal N
// and D both lie inside the fit's stated data ranges, dashed where either lies outside, and dotted
// where a range is not stated (review M1).

import type { Data } from "plotly.js";
import type { Atlas } from "../data";
import { byline } from "../data";
import type { Law, SourceOut } from "../generated/types";
import { fmt } from "../lib/format";
import { allocationKind, chinchillaOptimum, grid, paramValues, SEGMENT_STYLE, splitByKind } from "../lib/lawModel";
import { baseLayout, draw } from "../lib/plot";
import { slotColor, token } from "../theme";
import { h } from "../ui/dom";
import { dataTable } from "../ui/parts";

/**
 * Chinchilla-form loss fits for text language-model pretraining (the pretraining chapter). Fits for
 * other modalities use other tokenizers, so their tokens per parameter are not comparable here.
 */
function chinchillaLaws(atlas: Atlas): { source: SourceOut; law: Law }[] {
  return atlas.sources
    .filter((source) => source.categories[0] === "pretraining")
    .flatMap((source) => source.laws.filter((law) => law.form === "chinchilla").map((law) => ({ source, law })));
}

export function computeOptimalTool(atlas: Atlas): HTMLElement {
  // At most eight colour slots; any further fits are named below the chart instead of silently dropped.
  const all = chinchillaLaws(atlas);
  const laws = all.slice(0, 8);
  const omitted = all.slice(8).map(({ source, law }) => `${byline(source)}: ${law.name}`);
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
    const traces: Data[] = laws.flatMap(({ source, law }, i) => {
      const name = `${byline(source)} ${source.date.slice(0, 4)}: ${law.name}`;
      const allocs = cs.map((c) => chinchillaOptimum(paramValues(law), c));
      const segs = splitByKind(cs, allocs.map((a) => a.tokensPerParam), allocs.map((a) => allocationKind(law, a)));
      // The legend shows the line style of the stretch inside the data when there is one.
      const legendIndex = Math.max(0, segs.findIndex((seg) => seg.kind === "fitted"));
      return segs.map((seg, j): Data => ({
        type: "scatter",
        mode: "lines",
        name,
        legendgroup: name,
        showlegend: j === legendIndex,
        x: seg.x,
        y: seg.y,
        line: { color: slotColor(i + 1), width: 2, dash: SEGMENT_STYLE[seg.kind].dash },
        opacity: SEGMENT_STYLE[seg.kind].opacity,
        hovertemplate: `C %{x:.3~s} FLOPs<br><b>%{y:.1f} tokens per parameter</b><br>${SEGMENT_STYLE[seg.kind].label}<extra>%{fullData.name}</extra>`,
      }));
    });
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
        ["Fit", "Optimal parameters", "Optimal tokens", "Tokens per parameter", "Predicted loss", "Relative to the fit's data"],
        laws.map(({ source, law }) => {
          const o = chinchillaOptimum(paramValues(law), C);
          return [`${byline(source)} ${source.date.slice(0, 4)}: ${law.name}`, fmt(o.N, 3), fmt(o.D, 3), o.tokensPerParam.toFixed(1), o.loss.toFixed(3), SEGMENT_STYLE[allocationKind(law, o)].label];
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
    h("p", {}, "For a loss L = E + A/N^α + B/D^β and a budget C = 6ND, the loss-minimizing split has a closed form (Hoffmann et al. 2022, Eq. 4). Each line applies it to one published set of constants for text language-model pretraining; fits for other modalities use other tokenizers and are not comparable here. Markers are allocations tabulated directly in a source."),
    h("label", { class: "slider" }, h("span", {}, "Training budget"), input, out),
    chart,
    h("p", { class: "small muted" }, "Solid: the optimal model and data sizes both lie inside the ranges the fit was made on. Dashed: at least one lies outside, so the line is an extrapolation. Dotted: the source does not state one of the ranges."),
    omitted.length ? h("p", { class: "small muted" }, `Not drawn (colour slots exhausted): ${omitted.join("; ")}.`) : "",
    h("p", { class: "small muted" }, "The optimal split depends strongly on the fitted exponents. Fits that agree inside their data can disagree by a large factor once extrapolated, and the original Chinchilla parametric fit is disputed (see Disagreements)."),
    tableBox,
  );
}
