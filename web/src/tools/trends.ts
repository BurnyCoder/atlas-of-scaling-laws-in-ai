// Trend explorers: METR time horizons (with reproduction A1) and Epoch training compute (A2).
// Global context: each explorer plots the released data points, our pre-registered refits for every
// analysis window (from results/*.json), and the published estimate, so readers can see how much a
// headline growth rate depends on the window and filters.

import type { Data } from "plotly.js";
import type { Atlas } from "../data";
import type { Law } from "../generated/types";
import { fmt, fmtYear } from "../lib/format";
import { baseLayout, draw } from "../lib/plot";
import { loadResult, trendAt, type A1Result, type A2Result, type FitLine } from "../lib/results";
import { slotColor, token } from "../theme";
import { escapeHtml, h } from "../ui/dom";
import { dataTable } from "../ui/parts";

const WINDOW_LABELS: Record<string, string> = {
  A1a_from_2023_sota_le16h: "From 2023, state-of-the-art models, horizon ≤ 16 h (METR's filter)",
  A1b_all_time_sota_le16h: "All years, state-of-the-art models, horizon ≤ 16 h",
  A1c_from_2024_sota_le16h: "From 2024, state-of-the-art models, horizon ≤ 16 h",
  A1d_from_2023_all_models_le16h: "From 2023, all models (not only state of the art), horizon ≤ 16 h",
  A1e_from_2023_sota_including_over16h: "From 2023, state-of-the-art models, including horizons over 16 h",
  A2a_notable_2010_to_blog_date: "Notable models, 2010 to the 2024 blog post's date",
  A2b_notable_2010_to_today: "Notable models, 2010 to the dataset's latest entry",
  A2c_frontier_2010_to_today: "Frontier models only, 2010 to the latest entry",
  A2d_running_top10_2010_to_blog_date: "Running top ten by training compute (ranked among models from 2010 on), 2010 to the 2024 blog post's date",
  A2e_running_top10_full_history_2010_to_blog_date: "Running top ten by training compute (ranked among all earlier models), 2010 to the 2024 blog post's date",
};

function findLaw(atlas: Atlas, sourceId: string, lawId: string): Law | undefined {
  return atlas.byId.get(sourceId)?.laws.find((l) => l.id === lawId);
}

/** Line trace for a fitted exponential: solid over the fitted span, dashed beyond it. */
function trendTraces(line: FitLine, span: [number, number], until: number, color: string, name: string): Data[] {
  const solidX = Array.from({ length: 50 }, (_, i) => span[0] + ((span[1] - span[0]) * i) / 49);
  const dashX = [span[1], until];
  return [
    { type: "scatter", mode: "lines", name, x: solidX, y: solidX.map((t) => trendAt(line, t)), line: { color, width: 2 }, hovertemplate: `%{y:.3~s}<extra>${escapeHtml(name)}</extra>` },
    { type: "scatter", mode: "lines", name: `${name} (extrapolated)`, showlegend: false, x: dashX, y: dashX.map((t) => trendAt(line, t)), line: { color, width: 2, dash: "dash" }, hoverinfo: "skip" },
  ];
}

function pointTraces(law: Law, color: string, keep?: (label: string) => boolean): Data[] {
  const groups = new Map<string, typeof law.points>();
  for (const p of law.points) {
    if (keep && !keep(p.label)) continue;
    const key = p.series || "data";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key)!.push(p);
  }
  return [...groups.entries()].map(([series, pts], i) => ({
    type: "scatter",
    mode: "markers",
    name: series,
    x: pts.map((p) => p.x),
    y: pts.map((p) => p.y),
    marker: { size: 9, color: i === 0 ? color : token("--muted"), line: { color: token("--surface"), width: 1.5 } },
    error_y: pts.some((p) => p.y_err) ? { type: "data", symmetric: false, array: pts.map((p) => (p.y_err ? p.y_err[1] - p.y : 0)), arrayminus: pts.map((p) => (p.y_err ? p.y - p.y_err[0] : 0)), color: i === 0 ? color : token("--muted"), thickness: 1, width: 0 } : undefined,
    customdata: pts.map((p) => [escapeHtml(p.label), escapeHtml(fmtYear(p.x))]),
    hovertemplate: "<b>%{customdata[0]}</b><br>%{customdata[1]}<br>%{y:.3~s}<extra></extra>",
  }));
}

/** The build date as a decimal year: dashed trend lines are extended to it, not to a hand-typed year (review m28). */
function buildYear(atlas: Atlas): number {
  const d = new Date(`${atlas.meta.build_date}T00:00:00Z`);
  const start = Date.UTC(d.getUTCFullYear(), 0, 1);
  return d.getUTCFullYear() + (d.getTime() - start) / (365.25 * 86400e3);
}

export function timeHorizonsTool(atlas: Atlas): HTMLElement {
  const law = findLaw(atlas, "metr2026timehorizons", "p50-horizon-trend");
  const chart = h("div", { class: "chart" });
  const info = h("div");
  const select = h("select", { "aria-label": "Fit window" }) as HTMLSelectElement;
  if (!law) return h("p", {}, "METR data not available.");
  void loadResult<A1Result>("a1_metr.json").then((res) => {
    if (!res) {
      info.replaceChildren(h("p", { class: "muted" }, "Run `uv run atlas derive metr` to compute the refits."));
      return;
    }
    for (const key of Object.keys(res.fits)) select.append(h("option", { value: key }, WINDOW_LABELS[key] ?? key));
    const color = slotColor(atlas.category.get("macro")?.slot ?? 7);
    const redraw = () => {
      const fit = res.fits[select.value];
      const xs = law.points.filter((p) => fit.models.includes(p.label)).map((p) => p.x);
      const span: [number, number] = [Math.min(...xs), Math.max(...xs)];
      const traces = [...pointTraces(law, color), ...trendTraces(fit.line, span, buildYear(atlas), token("--ink-2"), `Atlas refit: doubling every ${fit.doubling_days.toFixed(0)} days`)];
      void draw(chart, traces, baseLayout({ height: 460, xaxis: { title: { text: "Model release date" } }, yaxis: { type: "log", title: { text: "50% time horizon (minutes)" } } }));
    };
    select.addEventListener("change", redraw);
    redraw();
    const r = res.reproduction;
    info.replaceChildren(
      h(
        "div",
        { class: "callout" },
        h("strong", {}, `Reproduction A1: ${r.verdict}. `),
        `Our refit of METR's main window gives a doubling time of ${r.our_days.toFixed(1)} days; METR's estimate stored in the same data file is ${r.metr_days.toFixed(1)} days (95% CI ${r.metr_ci_days[0].toFixed(1)}–${r.metr_ci_days[1].toFixed(1)}). ${r.note}`,
      ),
      dataTable(
        ["Window and filter", "Models", "Doubling time (days)", "95% CI (bootstrap over models)"],
        Object.entries(res.fits).map(([k, f]) => [WINDOW_LABELS[k] ?? k, f.n, f.doubling_days.toFixed(1), `${f.doubling_days_ci[0].toFixed(1)} – ${Number.isFinite(f.doubling_days_ci[1]) ? f.doubling_days_ci[1].toFixed(1) : "∞"}`]),
        "a1-metr-refits.csv",
      ),
      h("p", { class: "small muted" }, `${res.method}. Data file sha256 ${res.data_sha256.slice(0, 12)}…, METR, CC BY 4.0.`),
    );
  });
  return h(
    "div",
    {},
    h("p", {}, "Each point is a model's 50% time horizon as measured by METR, with METR's confidence interval. The line is the atlas's own least-squares refit of the doubling time for the window you choose; dashed beyond the last fitted model. METR flags horizons above sixteen hours as unreliable."),
    h("div", { class: "filters" }, h("label", {}, "Fit window: ", select)),
    chart,
    info,
  );
}

export function computeTrendsTool(atlas: Atlas): HTMLElement {
  const law = atlas.sources.flatMap((s) => s.laws.filter((l) => l.dataset?.extractor === "epoch_training_compute"))[0];
  const chart = h("div", { class: "chart" });
  const info = h("div");
  const select = h("select", { "aria-label": "Fit" }) as HTMLSelectElement;
  if (!law) return h("p", { class: "muted" }, "The Epoch AI models dataset has not been added to the atlas yet.");
  void loadResult<A2Result>("a2_epoch.json").then((res) => {
    if (!res) return;
    for (const key of Object.keys(res.fits)) select.append(h("option", { value: key }, WINDOW_LABELS[key] ?? key));
    const color = slotColor(atlas.category.get("macro")?.slot ?? 7);
    const redraw = () => {
      const fit = res.fits[select.value];
      const until = (fit.config.until as string | null) ?? null;
      const lastX = until ? Number(until.slice(0, 4)) + 0.4 : Math.max(...law.points.map((p) => p.x));
      const traces = [
        ...pointTraces(law, color),
        ...trendTraces(fit.line, [2010, lastX], buildYear(atlas), token("--ink-2"), `Atlas refit: ×${fit.growth_per_year.toFixed(2)} per year`),
      ];
      void draw(chart, traces, baseLayout({ height: 480, xaxis: { title: { text: "Publication date" } }, yaxis: { type: "log", title: { text: "Training compute (FLOP)" } } }));
    };
    select.addEventListener("change", redraw);
    redraw();
    const r = res.reproduction;
    info.replaceChildren(
      h(
        "div",
        { class: "callout" },
        h("strong", {}, `Reproduction A2: ${r.verdict}. `),
        `Restricted to models published before Epoch's 2024 analysis, our refit gives ×${r.our_growth.toFixed(2)} per year; Epoch published ×${res.published.growth_per_year} (90% CI ${res.published.ci90[0]}–${res.published.ci90[1]}). ${r.note}`,
      ),
      dataTable(
        ["Data", "Models", "Growth per year", "90% CI", "Doubling (months)"],
        Object.entries(res.fits).map(([k, f]) => [WINDOW_LABELS[k] ?? k, f.n, `×${f.growth_per_year.toFixed(2)}`, `×${f.growth_per_year_ci[0].toFixed(2)} – ×${f.growth_per_year_ci[1].toFixed(2)}`, f.doubling_months.toFixed(1)]),
        "a2-epoch-refits.csv",
      ),
      h("p", { class: "small muted" }, `${res.method}. Data: Epoch AI, CC BY 4.0 (sha256 ${res.data_sha256.slice(0, 12)}…).`),
    );
  });
  return h(
    "div",
    {},
    h("p", {}, `Each point is a notable AI model with an estimated training compute in Epoch AI's dataset (${law.points.length} models since 2010). The line is the atlas's least-squares refit for the chosen data selection.`),
    h("div", { class: "filters" }, h("label", {}, "Fit: ", select)),
    chart,
    info,
    h("p", { class: "small muted" }, `Values ${fmt(1e20)} and similar are FLOP counts; Epoch's estimates carry their own uncertainty, which is not shown.`),
  );
}
