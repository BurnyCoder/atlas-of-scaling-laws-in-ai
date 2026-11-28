// Law card: interactive chart plus everything needed to audit it.
// Global context: this is the "law explorer" of the atlas. For one law it draws
//   * the curve evaluated from the source's constants (solid inside the fitted range, dashed outside,
//     dotted everywhere when the source states no fitted range),
//   * the source's points with provenance-specific markers and error bars,
//   * sliders for the form's other inputs, with a warning when a slider leaves the fitted range,
// and lists the equation (generated LaTeX), each constant with its locator and verification badge,
// reported statistics, the experimental setup, a data table and a CSV download.

import type { Data, Layout, Shape } from "plotly.js";
import type { Atlas } from "../data";
import { lawIndex, sourceSlot } from "../data";
import { FORMS } from "../generated/forms";
import type { Axis, Law, Point, SourceOut } from "../generated/types";
import { fmt } from "../lib/format";
import { curveSegments, decadesOutside, defaultInputs, plotRange, SEGMENT_STYLE } from "../lib/lawModel";
import { baseLayout, draw, PROVENANCE_STYLE } from "../lib/plot";
import { slotColor, token } from "../theme";
import { escapeHtml, h } from "../ui/dom";
import { dataTable, locatorLink, locatorText, statTile, tex, verdictBadge } from "../ui/parts";
import { axisTitle, fmtX, inputSliders } from "../ui/sliders";

/**
 * Verdict counts over the checked items of some sources, keeping apart what the script found in the
 * text (verbatim, near, found) from weak matches (a common number with no describing words nearby)
 * and manual checks (not found by the script; checked by a person), so neither is reported as found.
 */
export function verdictCounts(sources: SourceOut[]): { found: number; weak: number; manual: number; total: number } {
  const c = { found: 0, weak: 0, manual: 0, total: 0 };
  for (const s of sources) {
    for (const v of Object.values(s.verification)) {
      c.total++;
      if (v.status === "weak") c.weak++;
      else if (v.status === "manual") c.manual++;
      else if (["verbatim", "near", "found"].includes(v.status)) c.found++;
    }
  }
  return c;
}

const CHECKS_TITLE =
  "Found: the script found the quote or number in the source text (anywhere in it, not necessarily at the cited location). Weak: a common number was found but without describing words nearby, which is weak evidence. Manual: the script could not find it (for example, it is in an equation image or a figure), and a person checked it and recorded where. Meaning (symbol, unit, axis, sign) is not machine-checked.";

/** Badge such as "40/42 found in source · 1 weak · 1 manual"; `label` replaces "found in source". */
export function checksBadge(sources: SourceOut[], label = "found in source"): HTMLElement | null {
  const c = verdictCounts(sources);
  if (!c.total) return null;
  const extra = [c.weak ? `${c.weak} weak` : "", c.manual ? `${c.manual} manual` : ""].filter(Boolean);
  return h("span", { class: `badge ${c.found === c.total ? "ok" : "warn"}`, title: CHECKS_TITLE }, [`${c.found}/${c.total}${label ? " " + label : ""}`, ...extra].join(" · "));
}

/** Group points into traces by series (or provenance when no series is given). */
function groupPoints(points: Point[]): Map<string, Point[]> {
  const groups = new Map<string, Point[]>();
  for (const p of points) {
    const key = p.series || PROVENANCE_STYLE[p.provenance].label;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key)!.push(p);
  }
  return groups;
}

/** Plotly traces for a law at the given slider values. */
export function lawTraces(law: Law, inputs: Record<string, number>, color: string, opts: { showFit?: boolean; name?: string; symbol?: string } = {}): Data[] {
  const traces: Data[] = [];
  const range = plotRange(law);
  if (law.form && law.x.symbol && range) {
    let marked = false;
    for (const seg of curveSegments(law, range[0], range[1], inputs)) {
      const style = SEGMENT_STYLE[seg.kind];
      const base = opts.name ?? "Fitted law";
      // With several curves on one chart, a marker at the end of each curve's legend segment gives a
      // second cue besides colour (review m27); sizes are zero except at the last point.
      const markEnd = opts.symbol !== undefined && seg.kind !== "extrapolated" && !marked;
      if (markEnd) marked = true;
      traces.push({
        type: "scatter",
        mode: markEnd ? "lines+markers" : "lines",
        ...(markEnd ? { marker: { symbol: opts.symbol, color, size: seg.x.map((_, k) => (k === seg.x.length - 1 ? 9 : 0)), line: { color: token("--surface"), width: 1 } } } : {}),
        x: seg.x,
        y: seg.y,
        // The fitted stretch carries the plain name; the others say what they are.
        name: seg.kind === "fitted" ? base : `${opts.name ? opts.name + " · " : ""}${style.label}`,
        legendgroup: opts.name ?? "law",
        showlegend: seg.kind !== "extrapolated",
        line: { color, width: 2, dash: style.dash },
        opacity: style.opacity,
        hovertemplate: `${escapeHtml(law.x.label)} %{x:.3~s}<br><b>%{y:.4~g}</b> ${escapeHtml(law.y.unit)}<br>${style.label}<extra>${escapeHtml(opts.name ?? "")}</extra>`,
      });
    }
  }
  const groups = groupPoints(law.points);
  let i = 0;
  for (const [name, pts] of groups) {
    const prov = pts[0].provenance;
    const style = PROVENANCE_STYLE[prov];
    // Two series read as "main vs. other" (e.g. state of the art or not): main color and gray.
    // Three or more are distinct groups (tasks, models): fixed palette slots in order.
    const c = groups.size >= 3 ? slotColor((i % 8) + 1) : i === 0 ? color : token("--muted");
    const hasYErr = pts.some((p) => p.y_err);
    const hasXErr = pts.some((p) => p.x_err);
    traces.push({
      type: "scatter",
      mode: "markers",
      name: groups.size > 1 || law.form ? name : style.label,
      x: pts.map((p) => p.x),
      y: pts.map((p) => p.y),
      marker: {
        symbol: style.symbol,
        size: prov === "dataset" && pts.length > 60 ? 7 : 10,
        color: c,
        line: style.symbol.endsWith("open") ? { color: c, width: 2 } : { color: token("--surface"), width: 1.5 },
      },
      error_y: hasYErr
        ? { type: "data", symmetric: false, array: pts.map((p) => (p.y_err ? p.y_err[1] - p.y : 0)), arrayminus: pts.map((p) => (p.y_err ? p.y - p.y_err[0] : 0)), color: c, thickness: 1, width: 0 }
        : undefined,
      error_x: hasXErr
        ? { type: "data", symmetric: false, array: pts.map((p) => (p.x_err ? p.x_err[1] - p.x : 0)), arrayminus: pts.map((p) => (p.x_err ? p.x - p.x_err[0] : 0)), color: c, thickness: 1, width: 0 }
        : undefined,
      customdata: pts.map((p) => [escapeHtml(fmtX(law.x, p.x)), escapeHtml(fmt(p.y)), escapeHtml(p.label), PROVENANCE_STYLE[p.provenance].label, escapeHtml(locatorText(p.locator))]),
      hovertemplate: `<b>%{customdata[1]}</b> ${escapeHtml(law.y.unit)}<br>${escapeHtml(law.x.label)}: %{customdata[0]}<br>%{customdata[2]}<br>%{customdata[3]} · %{customdata[4]}<extra></extra>`,
    });
    i++;
  }
  return traces;
}

/** Break a long axis title into two lines (Plotly accepts <br> in titles) so narrow charts keep it whole. */
export function wrapTitle(title: string, max = 38): string {
  const safe = escapeHtml(title);
  if (title.length <= max) return safe;
  const mid = Math.floor(title.length / 2);
  const left = title.lastIndexOf(" ", mid), right = title.indexOf(" ", mid);
  const cut = left === -1 ? right : right === -1 ? left : mid - left <= right - mid ? left : right;
  return cut === -1 ? safe : `${escapeHtml(title.slice(0, cut))}<br>${escapeHtml(title.slice(cut + 1))}`;
}

/** Shaded rectangle marking the fitted x range. */
function fitShape(law: Law): Partial<Shape>[] {
  if (!law.x.fit_range || !law.form) return [];
  return [{ type: "rect", xref: "x", yref: "paper", x0: law.x.fit_range[0], x1: law.x.fit_range[1], y0: 0, y1: 1, fillcolor: token("--fit-wash"), line: { width: 0 }, layer: "below" }];
}

/** Layout for a law chart with the chosen axis scales. */
export function lawLayout(law: Law, scales: { x: Axis["scale"]; y: Axis["scale"] }, height = 380): Partial<Layout> {
  return baseLayout({
    height,
    shapes: fitShape(law),
    xaxis: { title: { text: wrapTitle(axisTitle(law.x)) }, type: scales.x },
    yaxis: { title: { text: wrapTitle(axisTitle(law.y)) }, type: scales.y },
    annotations: law.x.fit_range && law.form
      ? [{ x: Math.sqrt(law.x.fit_range[0] * law.x.fit_range[1]), xref: "x", y: 1, yref: "paper", yanchor: "bottom", text: "fitted range", showarrow: false, font: { size: 11, color: token("--muted") } }]
      : [],
  });
}

/** Plain-language summary of what the chart shows (also read by screen readers). */
function summaryText(law: Law): string {
  const parts: string[] = [];
  if (law.form) {
    const form = FORMS[law.form];
    parts.push(`Curve: ${form.name.toLowerCase()} evaluated with the source's constants.`);
    if (law.x.fit_range) parts.push(`Solid where the law was fitted (${fmtX(law.x, law.x.fit_range[0])} to ${fmtX(law.x, law.x.fit_range[1])} ${law.x.unit}), dashed where it is extrapolated.`);
    else parts.push("The source does not state the fitted range for this axis, so the whole curve is dotted: no part of it is marked as inside the data.");
  }
  if (law.points.length) {
    const provs = [...new Set(law.points.map((p) => PROVENANCE_STYLE[p.provenance].label.toLowerCase()))];
    parts.push(`${law.points.length} points (${provs.join(", ")}).`);
  }
  return parts.join(" ");
}

function howToRead(law: Law): HTMLElement {
  const items = [
    law.x.scale === "log" || law.y.scale === "log" ? "Log axes: each gridline step multiplies the value; a power law is a straight line." : null,
    law.form ? "Solid line: the law inside the range it was fitted on. Dashed line: extrapolation beyond the data. Dotted line: the source does not state the range it was fitted on." : null,
    law.points.length ? "Marker shape shows where a number comes from: filled circle = table or dataset, diamond = text, hollow = digitized from a figure." : null,
    law.points.some((p) => p.y_err || p.x_err) ? "Error bars: confidence intervals from the source, or the reading uncertainty of a digitized point." : null,
    "Hover a point or the line for its value and its exact location in the source.",
  ].filter(Boolean) as string[];
  return h("details", { class: "how-to" }, h("summary", {}, "How to read this chart"), h("ul", {}, items.map((t) => h("li", {}, t))));
}

/** Table of the constants with uncertainty, locator and verification status. */
function constantsTable(source: SourceOut, law: Law, li: number): HTMLElement | null {
  const rows = Object.entries(law.params);
  if (!rows.length) return null;
  return h(
    "table",
    { class: "data" },
    h("thead", {}, h("tr", {}, ["Constant", "Value", "Uncertainty", "Where", "Check"].map((c) => h("th", { scope: "col" }, c)))),
    h(
      "tbody",
      {},
      rows.map(([name, p]) =>
        h(
          "tr",
          {},
          h("td", {}, name),
          h("td", {}, fmt(p.value, 6)),
          h("td", {}, p.ci ? `CI ${fmt(p.ci[0])} – ${fmt(p.ci[1])}` : p.se !== null ? `± ${fmt(p.se)} (SE)` : "not reported"),
          h("td", {}, locatorLink(source, p.locator)),
          h("td", {}, verdictBadge(source.verification[`laws.${li}.params.${name}`])),
        ),
      ),
    ),
  );
}

function statsTiles(source: SourceOut, law: Law, li: number): HTMLElement | null {
  const entries = Object.entries(law.stats);
  if (!entries.length) return null;
  return h(
    "div",
    { class: "grid cols-4" },
    entries.map(([name, s]) =>
      statTile(
        name.replace(/_/g, " "),
        fmt(s.value, 6) + (s.ci ? ` (${fmt(s.ci[0])}–${fmt(s.ci[1])})` : ""),
        h("span", {}, locatorLink(source, s.locator), " ", verdictBadge(source.verification[`laws.${li}.stats.${name}`]), s.note ? h("span", { class: "muted" }, " ", s.note) : null),
      ),
    ),
  );
}

function setupList(law: Law): HTMLElement {
  const s = law.setup;
  const rows: [string, string][] = [
    ["Metric", s.metric + (s.metric_unit ? ` (${s.metric_unit})` : "")],
    ["Evaluation set", s.eval_set],
    ["Tokenizer", s.tokenizer],
    ["Parameter count", s.param_def === "not-applicable" ? "" : s.param_def],
    ["Compute unit", s.compute_unit],
    ["FLOP convention", s.flop_convention],
    ["Loss", s.loss_kind === "not-applicable" ? "" : `${s.loss_kind} loss`],
    ["Fit method", law.fit_method],
    ["Notes", s.notes],
  ];
  return h("dl", { class: "glossary small" }, rows.filter(([, v]) => v).map(([k, v]) => [h("dt", {}, k), h("dd", {}, v)]));
}

/** Table view of a law (its points, or sampled curve values at the current inputs) with CSV download. */
export function lawDataTable(source: SourceOut, law: Law, inputs: Record<string, number>): HTMLElement {
  if (law.points.length) {
    return dataTable(
      [law.x.label, law.y.label, "low", "high", "label", "provenance", "where"],
      law.points.map((p) => [fmtX(law.x, p.x), p.y, p.y_err?.[0] ?? "", p.y_err?.[1] ?? "", p.label, p.provenance, locatorText(p.locator)]),
      `${source.id}-${law.id}.csv`,
    );
  }
  return dataTable([law.x.label, law.y.label, "region"], curveRows(law, inputs), `${source.id}-${law.id}-curve.csv`);
}

/** Sampled curve values for the data table of a form-only law. */
function curveRows(law: Law, inputs: Record<string, number>): (string | number)[][] {
  const range = plotRange(law);
  if (!range || !law.form) return [];
  const segs = curveSegments(law, range[0], range[1], inputs, 13);
  return segs.flatMap((s) => s.x.map((x, i) => [fmtX(law.x, x), fmt(s.y[i], 5), SEGMENT_STYLE[s.kind].label]));
}

/** Query parameters of the hash route ("#/source/x?law=y&y.D=1e12"). */
function hashParams(): URLSearchParams {
  return new URLSearchParams(location.hash.split("?")[1] ?? "");
}

/** Store a slider value in the URL (shareable "what if" views) without triggering navigation. */
function rememberInput(law: Law, key: string, value: number): void {
  const params = hashParams();
  params.set(`${law.id}.${key}`, value.toPrecision(4));
  const path = location.hash.split("?")[0] || "#/";
  history.replaceState(null, "", `${location.pathname}${location.search}${path}?${params.toString()}`);
}

/** A complete, interactive card for one law. */
export function lawCard(atlas: Atlas, source: SourceOut, law: Law): HTMLElement {
  const li = lawIndex(source, law);
  const color = slotColor(sourceSlot(atlas, source));
  const inputs = defaultInputs(law);
  for (const key of Object.keys(inputs)) {
    const fromUrl = Number(hashParams().get(`${law.id}.${key}`));
    if (hashParams().has(`${law.id}.${key}`) && Number.isFinite(fromUrl)) inputs[key] = fromUrl;
  }
  const scales = { x: law.x.scale, y: law.y.scale };
  const hasChart = (law.form && law.x.symbol) || law.points.length > 0;
  const chartEl = h("div", { class: "chart", role: "img", "aria-label": `${law.name}. ${summaryText(law)}` });
  const warning = h("p", { class: "extrapolation-warning", hidden: true });
  const tableBox = h("div", { hidden: true });

  const redraw = () => {
    if (!hasChart) return;
    void draw(chartEl, lawTraces(law, inputs, color), lawLayout(law, scales));
    const outside = Object.entries(law.other_inputs)
      .map(([k, a]) => [k, a, decadesOutside(inputs[k], a.fit_range)] as const)
      .filter(([, , d]) => d > 0.01);
    warning.hidden = outside.length === 0;
    warning.textContent = outside.map(([k, a, d]) => `${a.label} = ${fmt(inputs[k])} is ${d.toFixed(1)} orders of magnitude beyond the fitted range: extrapolation.`).join(" ");
  };

  const sliders = inputSliders(law, inputs, (key, value) => {
    rememberInput(law, key, value);
    redraw();
  });

  const toggle = (axisKey: "x" | "y") => {
    const btn = h("button", { type: "button", "aria-pressed": String(scales[axisKey] === "log") }, `log ${axisKey}`);
    btn.addEventListener("click", () => {
      scales[axisKey] = scales[axisKey] === "log" ? "linear" : "log";
      btn.setAttribute("aria-pressed", String(scales[axisKey] === "log"));
      redraw();
    });
    return btn;
  };

  const showData = h("button", { type: "button", "aria-pressed": "false" }, "Show data");
  showData.addEventListener("click", () => {
    tableBox.hidden = !tableBox.hidden;
    showData.setAttribute("aria-pressed", String(!tableBox.hidden));
    if (!tableBox.hidden) {
      tableBox.replaceChildren(lawDataTable(source, law, inputs));
    }
  });

  const form = law.form ? FORMS[law.form] : null;
  const card = h(
    "section",
    { class: "law card", id: `law-${law.id}` },
    h("h3", {}, law.name),
    h("p", {}, law.summary),
    h(
      "div",
      { class: "law-grid" },
      h(
        "div",
        {},
        hasChart ? [h("div", { class: "chart-tools" }, toggle("x"), toggle("y"), showData), sliders, warning, chartEl, h("p", { class: "summary-text" }, summaryText(law)), howToRead(law), tableBox] : null,
        statsTiles(source, law, li),
      ),
      h(
        "div",
        {},
        form ? [h("h4", {}, "Equation"), tex(`${form.output} = ${form.latex}`), h("p", { class: "small muted" }, form.description)] : null,
        constantsTable(source, law, li),
        h("h4", {}, "Setup"),
        setupList(law),
        law.notes ? h("p", { class: "small" }, law.notes) : null,
      ),
    ),
  );
  // Draw after the card is attached so the responsive chart takes its final width.
  if (hasChart) requestAnimationFrame(redraw);
  return card;
}
