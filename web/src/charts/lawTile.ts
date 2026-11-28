// Overview tile: a compact, interactive view of one law or of several laws drawn together.
// Global context: the overview page (#/overview) shows the curated "most important" laws from
// data/overview.yaml. Each tile reuses the law explorer's traces (curve from the generated evaluator,
// solid inside the fitted range and dashed outside, provenance markers, error bars) and its sliders,
// then adds the equation, key constants with verification status, an explanation, the source's quote
// and a link to the full explorer. Several laws in one tile share axis units (checked by the build)
// and get fixed palette slots in list order, so a curve keeps its color when others are hidden.

import type { Data } from "plotly.js";
import type { Atlas } from "../data";
import { byline, lawIndex, sourceSlot, verificationSummary } from "../data";
import { FORMS } from "../generated/forms";
import type { Law, OverviewItem, SourceOut } from "../generated/types";
import { fmt } from "../lib/format";
import { decadesOutside, defaultInputs } from "../lib/lawModel";
import { draw, whenVisible } from "../lib/plot";
import { slotColor } from "../theme";
import { h } from "../ui/dom";
import { badge, locatorText, quoteCard, tex, verdictBadge } from "../ui/parts";
import { inputSliders } from "../ui/sliders";
import { lawDataTable, lawLayout, lawTraces } from "./lawChart";

const MAX_SERIES = 8; // dataviz: never a ninth categorical hue

interface Ref {
  source: SourceOut;
  law: Law;
}

const drawable = (law: Law) => Boolean((law.form && law.x.symbol) || law.points.length || law.dataset);

/** Resolve "source/law" references (validated at build time). */
function resolve(atlas: Atlas, refs: string[]): Ref[] {
  return refs.flatMap((ref) => {
    const [sid, lid] = ref.split("/");
    const source = atlas.byId.get(sid);
    const law = source?.laws.find((l) => l.id === lid);
    return source && law ? [{ source, law }] : [];
  });
}

/** Short label of a law inside a multi-law tile (drops a shared prefix such as "ScaleRL "). */
function shortName(law: Law): string {
  return law.name.replace(/\s*\((Table|Eq\.)[^)]*\)\s*$/, "");
}

/** "α = 0.34 · β = 0.28": exponents first (from the form's metadata), else the first constants. */
function keyConstants(law: Law): string {
  const form = law.form ? FORMS[law.form] : undefined;
  const names = form && Object.keys(form.exponents).length ? Object.keys(form.exponents) : Object.keys(law.params).slice(0, 3);
  return names
    .filter((n) => n in law.params)
    .map((n) => `${n.replace(/^alpha/, "α").replace(/^beta/, "β").replace(/^gamma/, "γ")} = ${fmt(law.params[n].value, 4)}`)
    .join(" · ");
}

/** Number tiles for a stats-only law: each reported statistic with its location and check. */
function statChips(ref: Ref): HTMLElement {
  const li = lawIndex(ref.source, ref.law);
  return h(
    "div",
    { class: "stat-chips" },
    h("p", { class: "small", style: "margin:0.2rem 0" }, h("strong", {}, ref.law.name)),
    Object.entries(ref.law.stats)
      .slice(0, 8)
      .map(([name, s]) =>
        h(
          "div",
          { class: "chip", title: `${locatorText(s.locator)}${s.note ? " · " + s.note : ""}` },
          h("span", { class: "chip-value" }, fmt(s.value, 5), s.ci ? h("span", { class: "muted" }, ` (${fmt(s.ci[0])}–${fmt(s.ci[1])})`) : null),
          h("span", { class: "chip-label" }, name.replace(/_/g, " ")),
          verdictBadge(ref.source.verification[`laws.${li}.stats.${name}`]),
        ),
      ),
  );
}

/** Marker shapes at the end of each overlaid curve, in fixed order like the palette. */
const END_SYMBOLS = ["circle", "square", "diamond", "triangle-up", "triangle-down", "cross", "x", "star"];

export function overviewTile(atlas: Atlas, item: OverviewItem): HTMLElement {
  const refs = resolve(atlas, item.laws);
  const drawn = refs.filter((r) => drawable(r.law));
  const statsOnly = refs.filter((r) => !drawable(r.law) && Object.keys(r.law.stats).length);
  const first = refs[0];
  const sources = [...new Map(refs.map((r) => [r.source.id, r.source])).values()];
  const chapterColor = slotColor(sourceSlot(atlas, first.source));
  const multi = drawn.length > 1;
  const colorOf = (i: number) => (multi ? slotColor((i % MAX_SERIES) + 1) : chapterColor);
  // Inputs shared by name across the drawn laws (e.g. D for Chinchilla fits, R_0 for sigmoids).
  const inputs: Record<string, number> = Object.assign({}, ...drawn.slice().reverse().map((r) => defaultInputs(r.law)));
  const base = drawn[0]?.law;
  const scales = base ? { x: base.x.scale, y: base.y.scale } : { x: "log" as const, y: "log" as const };
  const chart = h("div", { class: "chart small", role: "img", "aria-label": item.title || first.law.name });
  const warning = h("p", { class: "extrapolation-warning", hidden: true });

  const redraw = () => {
    if (!base) return;
    const traces: Data[] = drawn.slice(0, MAX_SERIES).flatMap((r, i) => lawTraces(r.law, inputs, colorOf(i), multi ? { name: shortName(r.law), symbol: END_SYMBOLS[i % END_SYMBOLS.length] } : {}));
    // Shade the fitted range only when every curve shares it; otherwise each curve's dashing shows it.
    const sameFit = drawn.every((r) => JSON.stringify(r.law.x.fit_range) === JSON.stringify(base.x.fit_range));
    const layoutLaw = sameFit ? base : { ...base, x: { ...base.x, fit_range: null } };
    const layout = lawLayout(layoutLaw, scales, 340);
    // Legend above the plot so it never collides with the x-axis title; none for a lone curve.
    const named = traces.filter((t) => (t as { showlegend?: boolean }).showlegend !== false).length;
    const showLegend = multi || drawn.some((r) => r.law.points.length || r.law.dataset);
    const rows = Math.ceil(named / 2);
    layout.showlegend = showLegend;
    layout.legend = { orientation: "h", x: 0, y: 1, yanchor: "bottom", font: { size: 11 } };
    layout.margin = { ...(layout.margin ?? {}), t: showLegend ? 18 + 20 * rows : 24 };
    layout.height = 320 + (showLegend ? 20 * rows : 0);
    if (showLegend) layout.annotations = []; // the "fitted range" label would sit under the legend
    void draw(chart, traces, layout);
    // Check every drawn law's own fitted ranges, not just the first law's (review m27).
    const outside = drawn
      .flatMap((r) => Object.entries(r.law.other_inputs).map(([k, a]) => [r.law, a, decadesOutside(inputs[k], a.fit_range)] as const))
      .filter(([, , d]) => d > 0.01);
    warning.hidden = !outside.length;
    warning.textContent = outside
      .map(([law, a, d]) => `${multi ? shortName(law) + ": " : ""}${a.label} is ${d.toFixed(1)} orders of magnitude beyond the fitted range: extrapolation.`)
      .join(" ");
  };

  const toggle = (axisKey: "x" | "y") => {
    const btn = h("button", { type: "button", "aria-pressed": String(scales[axisKey] === "log") }, `log ${axisKey}`);
    btn.addEventListener("click", () => {
      scales[axisKey] = scales[axisKey] === "log" ? "linear" : "log";
      btn.setAttribute("aria-pressed", String(scales[axisKey] === "log"));
      redraw();
    });
    return btn;
  };

  // Table view of every drawn law (dataviz: each chart has a table twin), built on demand.
  const tableBox = h("div", { hidden: true });
  const dataToggle = h("button", { type: "button", "aria-pressed": "false" }, "Show data");
  dataToggle.addEventListener("click", () => {
    tableBox.hidden = !tableBox.hidden;
    dataToggle.setAttribute("aria-pressed", String(!tableBox.hidden));
    if (!tableBox.hidden) tableBox.replaceChildren(...drawn.slice(0, MAX_SERIES).map((r) => h("div", {}, multi ? h("p", { class: "small" }, h("strong", {}, shortName(r.law))) : null, lawDataTable(r.source, r.law, inputs))));
  });

  const forms = [...new Set(drawn.map((r) => r.law.form).filter(Boolean))] as string[];
  const ver = sources.reduce((acc, s) => {
    const v = verificationSummary(s);
    return { pass: acc.pass + v.pass, total: acc.total + v.total };
  }, { pass: 0, total: 0 });
  const constantsRows = drawn.filter((r) => r.law.form && Object.keys(r.law.params).length);

  const tile = h(
    "article",
    { class: "card tile", "data-text": `${item.title} ${refs.map((r) => `${r.law.name} ${r.source.title} ${r.source.org}`).join(" ")}`.toLowerCase() },
    h("div", { class: "tile-band", style: `background:${chapterColor}` }),
    h("h3", {}, item.title || first.law.name),
    h(
      "p",
      { class: "small muted", style: "margin-top:0" },
      sources.map((s, i) => [i ? " · " : "", h("a", { href: `#/source/${s.id}` }, `${byline(s)} (${s.date.slice(0, 4)})`), ` ${s.org}`]),
    ),
    h(
      "div",
      { class: "badges" },
      badge(first.source.claim_strength),
      ver.total ? h("span", { class: `badge ${ver.pass === ver.total ? "ok" : "warn"}`, title: "Quotes, constants and table values found in the source text. Their meaning (symbol, unit, axis, sign) is not machine-checked." }, `${ver.pass}/${ver.total} found in source`) : null,
      sources.some((s) => s.vendor_reported) ? h("span", { class: "badge warn", title: "Reported by the developer about its own system" }, "vendor-reported") : null,
      sources.some((s) => s.disputes.length || atlas.sources.some((o) => o.disputes.some((d) => d.id === s.id))) ? h("a", { class: "badge warn", href: "#/disagreements" }, "disputed") : null,
    ),
    h("p", {}, item.note || first.law.summary),
    base
      ? [
          h("div", { class: "chart-tools" }, toggle("x"), toggle("y"), dataToggle, multi && drawn.length > MAX_SERIES ? h("span", { class: "small muted" }, `first ${MAX_SERIES} of ${drawn.length} curves shown`) : null),
          inputSliders(base, inputs, () => redraw()),
          warning,
          chart,
          tableBox,
        ]
      : null,
    statsOnly.map(statChips),
    forms.length ? h("div", { class: "tile-eq" }, forms.slice(0, 2).map((f) => tex(`${FORMS[f].output} = ${FORMS[f].latex}`))) : null,
    constantsRows.length
      ? h(
          "table",
          { class: "data compact" },
          h("tbody", {}, constantsRows.slice(0, MAX_SERIES).map((r, i) => h("tr", {}, multi ? h("td", {}, h("span", { class: "line-key", style: `border-color:${colorOf(i)}` }), shortName(r.law)) : null, h("td", {}, keyConstants(r.law))))),
        )
      : null,
    h(
      "details",
      { class: "how-to" },
      h("summary", {}, "Explain it"),
      h("p", {}, h("strong", {}, "In plain language. "), first.source.explain.layman),
      h("p", {}, h("strong", {}, "For experts. "), first.source.explain.expert),
      first.source.quotes[0] ? quoteCard(first.source, first.source.quotes[0], 0) : null,
      // One caveat per source on the tile, so an overlay never hides the caveats of its later sources (review m27).
      sources.map((s) => (s.caveats[0] ? h("p", { class: "small" }, h("strong", {}, sources.length > 1 ? `Caveat (${byline(s)}). ` : "Caveat. "), s.caveats[0].text) : null)),
    ),
    h("p", { class: "small" }, sources.map((s, i) => [i ? " · " : "", h("a", { href: `#/source/${s.id}?law=${refs.find((r) => r.source.id === s.id)?.law.id ?? ""}` }, `Open ${byline(s)} in the explorer →`)])),
  );
  if (base) whenVisible(chart, redraw);
  return tile;
}
