// Thin wrapper around Plotly: lazy loading, shared styling and lifecycle.
// Global context: Plotly's cartesian bundle (plotly.js-cartesian-dist-min, which includes scatter,
// heatmap and contour) is ~1.5 MB, so it is imported dynamically the first time a chart renders and
// lives in its own chunk. Every chart gets the same recessive chrome from the dataviz skill: hairline
// solid gridlines one step off the surface, muted axis text, no chart junk.
// Plotly reference: https://plotly.com/javascript/reference/

import type { Config, Data, Layout } from "plotly.js";
import { token } from "../theme";

type PlotlyModule = typeof import("plotly.js");
let plotly: Promise<PlotlyModule> | null = null;
const live = new Set<HTMLElement>(); // charts in the current view, purged on navigation

/** Load Plotly once (code-split chunk). */
export function loadPlotly(): Promise<PlotlyModule> {
  plotly ??= import("plotly.js-cartesian-dist-min").then((m) => {
    const P = (m.default ?? m) as unknown as PlotlyModule;
    // Export hook used by `uv run atlas figures` to render the site's charts for the paper and README.
    (window as unknown as { __atlasPlotly: PlotlyModule }).__atlasPlotly = P;
    return P;
  });
  return plotly;
}

/** Shared layout: fonts, colors and axes from the current theme tokens. */
export function baseLayout(extra: Partial<Layout> = {}): Partial<Layout> {
  // Phones: tighter margins and smaller text so axis titles and legends fit (mobile check, 375 px).
  const narrow = typeof window !== "undefined" && window.innerWidth < 640;
  const axis = {
    gridcolor: token("--grid"),
    linecolor: token("--axis"),
    tickcolor: token("--axis"),
    zeroline: false,
    showline: true,
    ticks: "outside" as const,
    exponentformat: "power" as const,
    automargin: true,
    title: { font: { color: token("--ink-2"), size: narrow ? 11 : 13 } },
    tickfont: { color: token("--muted"), size: narrow ? 10 : 12 },
  };
  return {
    font: { family: 'system-ui, -apple-system, "Segoe UI", sans-serif', color: token("--ink-2"), size: 13 },
    paper_bgcolor: token("--surface"),
    plot_bgcolor: token("--surface"),
    margin: narrow ? { l: 48, r: 8, t: 20, b: 48 } : { l: 64, r: 24, t: 24, b: 56 },
    hovermode: "closest",
    hoverlabel: { bgcolor: token("--surface"), bordercolor: token("--axis"), font: { color: token("--ink-1"), size: 13 } },
    legend: { orientation: "h", x: 0, y: narrow ? -0.35 : -0.22, font: { color: token("--ink-2"), size: narrow ? 10 : 12 } },
    ...extra,
    xaxis: { ...axis, ...(extra.xaxis ?? {}) },
    yaxis: { ...axis, ...(extra.yaxis ?? {}) },
  };
}

export const plotConfig: Partial<Config> = {
  responsive: true,
  displaylogo: false,
  scrollZoom: false, // page scrolling must not zoom charts (mobile and trackpads)
  modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d"],
  toImageButtonOptions: { format: "svg", filename: "atlas-chart" },
};

/** Draw or update a chart in `el`. */
export async function draw(el: HTMLElement, data: Data[], layout: Partial<Layout>): Promise<void> {
  const P = await loadPlotly();
  live.add(el);
  await P.react(el, data, layout, plotConfig);
}

let observer: IntersectionObserver | null = null;
const pending = new Map<Element, () => void>();

/**
 * Run `render` when `el` first scrolls near the viewport (pages with dozens of charts stay fast).
 * IntersectionObserver: https://developer.mozilla.org/en-US/docs/Web/API/Intersection_Observer_API
 */
export function whenVisible(el: HTMLElement, render: () => void): void {
  observer ??= new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const fn = pending.get(entry.target);
        pending.delete(entry.target);
        observer?.unobserve(entry.target);
        fn?.();
      }
    },
    { rootMargin: "400px 0px" },
  );
  pending.set(el, render);
  observer.observe(el);
}

/** Free every chart of the previous view (Plotly keeps listeners and WebGL contexts otherwise). */
export async function purgeAll(): Promise<void> {
  for (const el of pending.keys()) observer?.unobserve(el);
  pending.clear();
  if (!live.size) return;
  const P = await loadPlotly();
  for (const el of live) P.purge(el);
  live.clear();
}

/** Marker style per provenance level (shape and fill, never color alone; dataviz rule). */
export const PROVENANCE_STYLE: Record<string, { symbol: string; label: string; description: string }> = {
  equation: { symbol: "line", label: "Equation", description: "Curve evaluated from the published equation and constants." },
  table: { symbol: "circle", label: "Table", description: "Number copied from a table in the source." },
  text: { symbol: "diamond", label: "Text", description: "Number stated in the source's text." },
  dataset: { symbol: "circle", label: "Dataset", description: "Record from an official released dataset." },
  digitized: { symbol: "circle-open", label: "Digitized", description: "Read from a figure with a reproducible calibration (approximate; error bars show reading uncertainty)." },
  schematic: { symbol: "square-open", label: "Schematic", description: "Axes unlabelled in the source; only the shape is meaningful." },
};
