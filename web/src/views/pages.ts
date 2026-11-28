// Static explanatory pages: methodology, glossary and disagreements.
// Global context: methodology explains how every number on the site is grounded (provenance levels,
// verification, digitization, extrapolation); its statistics are computed from atlas.json.

import type { Data } from "plotly.js";
import type { Atlas } from "../data";
import { byline } from "../data";
import type { SourceOut } from "../generated/types";
import { fmt } from "../lib/format";
import { baseLayout, draw, PROVENANCE_STYLE } from "../lib/plot";
import { loadResult, type A1Result } from "../lib/results";
import { slotColor, token } from "../theme";
import { escapeHtml, h } from "../ui/dom";
import { dataTable } from "../ui/parts";

const REPO = "https://github.com/BurnyCoder/atlas-of-scaling-laws-in-ai";

/** Small inline SVG of a Plotly marker symbol, for the provenance legend. */
function markerIcon(symbol: string): SVGElement {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("width", "22");
  svg.setAttribute("height", "14");
  svg.setAttribute("aria-hidden", "true");
  const open = symbol.endsWith("open");
  let shape: SVGElement;
  if (symbol === "line") {
    shape = document.createElementNS(ns, "line");
    Object.entries({ x1: "1", y1: "7", x2: "21", y2: "7" }).forEach(([k, v]) => shape.setAttribute(k, v));
  } else if (symbol.startsWith("diamond")) {
    shape = document.createElementNS(ns, "polygon");
    shape.setAttribute("points", "11,1 17,7 11,13 5,7");
  } else if (symbol.startsWith("square")) {
    shape = document.createElementNS(ns, "rect");
    Object.entries({ x: "6", y: "2", width: "10", height: "10" }).forEach(([k, v]) => shape.setAttribute(k, v));
  } else {
    shape = document.createElementNS(ns, "circle");
    Object.entries({ cx: "11", cy: "7", r: "5" }).forEach(([k, v]) => shape.setAttribute(k, v));
  }
  shape.setAttribute("stroke", "currentColor");
  shape.setAttribute("stroke-width", "2");
  shape.setAttribute("fill", open || symbol === "line" ? "none" : "currentColor");
  svg.append(shape);
  return svg;
}

export function methodologyView(atlas: Atlas): HTMLElement {
  const statuses = new Map<string, number>();
  for (const s of atlas.sources) for (const v of Object.values(s.verification)) statuses.set(v.status, (statuses.get(v.status) ?? 0) + 1);
  const pfDay = 1e15 * 86400; // one petaFLOP/s sustained for one day
  return h(
    "article",
    {},
    h("h1", {}, "Methodology"),
    h("p", { class: "lede" }, "The atlas is a structured literature review. Its inclusion rules, extraction fields and verification thresholds were committed before any data was extracted."),
    h("p", {}, "Protocol: ", h("a", { href: `${REPO}/blob/main/reports/preregistration.md` }, "reports/preregistration.md"), ". Candidate sources: ", h("a", { href: `${REPO}/blob/main/data/candidates.csv` }, "data/candidates.csv"), ". Code and data: ", h("a", { href: REPO }, "GitHub"), "."),
    h("h2", {}, "Where every number comes from"),
    h("p", {}, "Each plotted value carries a provenance level, drawn with its own marker shape so that it never depends on color alone:"),
    h("div", { class: "provenance-legend" }, Object.entries(PROVENANCE_STYLE).map(([, s]) => [markerIcon(s.symbol), h("span", {}, h("strong", {}, s.label), ": ", s.description)])),
    h("h2", {}, "Verification"),
    h("p", {}, "A script fetches every source (the pinned arXiv version, else the page, with a browser and the Wayback Machine as fallbacks) and checks the curated data against the text:"),
    h(
      "ul",
      {},
      h("li", {}, "Quotes must appear verbatim after normalizing typography (minus signs, ligatures, curly quotes, line breaks). A near match counts only when every digit is identical."),
      h("li", {}, "Every constant and every value copied from a table must be written in the source, including forms such as 8.8 × 10¹³ or 1.5 Trillion."),
      h("li", {}, "Title, first author, first-version date, license and pinned version of arXiv papers must match arXiv's records."),
      h("li", {}, "Values from released datasets are checked against the committed data file, whose sha256 is recorded."),
      h("li", {}, "Verdicts are stored per item with a hash of the checked content, so editing a quote or a value invalidates its badge until it is verified again."),
    ),
    dataTable(["Verdict", "Items"], [...statuses.entries()].map(([k, v]) => [k, v]), "verification-summary.csv"),
    h("p", {}, "Consistency checks go further: where a source states a derived quantity (an allocation exponent, a predicted model size), the extracted constants must reproduce it. Mismatches found this way are reported on the source pages, not corrected."),
    h("h2", {}, "Quotes and copyright"),
    h("p", {}, "Quotes are short and attributed. Sources that are not openly licensed get one quote of at most 15 words. CC BY and CC0 sources get up to three quotes of at most 40 words. Equations and numbers are re-typeset, and no figure image is copied: every chart is redrawn from numbers."),
    h("h2", {}, "Digitized figures"),
    h("p", {}, "Some results exist only as figures. For these, a calibration file records the image's URL and hash, where the axis ticks are, and their values. A script then finds tick marks and markers automatically and converts pixels to data. When a log axis carries no numbers but shows the standard minor ticks, the decade length is inferred from the tick pattern, so only ratios along that axis are recoverable. Digitized points are hollow and carry reading-error bars."),
    h("h2", {}, "Fit ranges and extrapolation"),
    h("p", {}, "A law is drawn solid only inside the range of the data it was fitted on, shaded on the chart. Outside it the line is dashed. When a slider leaves the fitted range, the page states how many orders of magnitude beyond the data the value lies."),
    h("h2", {}, "Units and conventions"),
    h("ul", {}, h("li", {}, `One PF-day is ${fmt(pfDay)} FLOPs (one petaFLOP per second for a day).`), h("li", {}, "Parameter counts differ between papers (with or without embeddings, total or active); each law's setup states which."), h("li", {}, "Losses are only comparable within the same dataset and tokenizer; they are never converted between units here.")),
    h("h2", {}, "Limitations"),
    h(
      "ul",
      {},
      h("li", {}, "Inclusion depends on what the search found; coverage of non-English and industry-internal results is limited."),
      h("li", {}, "Vendor-reported results are flagged but cannot be independently checked."),
      h("li", {}, "Exponents from different setups are not commensurable and are never pooled."),
      h("li", {}, `Sources published after June 2026 were verified only by fetching the sources themselves. Sources in the atlas: ${atlas.sources.filter((s) => s.post_cutoff).length}.`),
    ),
  );
}

const GLOSSARY: [string, string][] = [
  ["Scaling law", "An empirical relationship, usually a power law, between a resource (parameters, data, compute, time, agents) and a performance measure."],
  ["Power law", "y = a·x^b. A straight line on log-log axes with slope b."],
  ["Irreducible loss", "The floor a loss curve approaches as resources grow; often interpreted as the entropy of the data."],
  ["Parameters (N)", "Number of trainable weights. Papers differ on whether embedding weights count; mixture-of-experts papers distinguish total from active parameters."],
  ["Training tokens (D)", "Number of tokens processed during training."],
  ["FLOPs", "Floating-point operations. Training compute is often approximated as C ≈ 6·N·D for dense transformers."],
  ["PF-day", "One petaFLOP per second sustained for one day, a compute unit used in early scaling papers."],
  ["Compute-optimal", "The split of a fixed compute budget between model size and data that minimizes loss."],
  ["Test-time compute", "Compute spent when answering: longer reasoning chains, more samples, voting, search or verification."],
  ["pass@k", "Probability that at least one of k sampled answers is correct; pass@1 is single-sample accuracy."],
  ["Coverage", "Fraction of problems solved by at least one of k samples (pass@k aggregated over problems)."],
  ["RL compute", "Compute spent on reinforcement-learning training after pretraining, e.g. GPU-hours of policy optimization."],
  ["Asymptote", "The value a saturating curve approaches as compute grows without bound."],
  ["Time horizon (50%)", "Length of tasks, measured by how long skilled humans take, that a model completes with probability one half (METR)."],
  ["Doubling time", "Time for an exponentially growing quantity to double: for growth rate r per year, ln 2 / ln(1 + r) years."],
  ["Extrapolation", "Using a law outside the range of the data it was fitted on."],
  ["Digitized", "Read from a published figure rather than from numbers stated in the source."],
];

export function glossaryView(): HTMLElement {
  return h("article", {}, h("h1", {}, "Glossary"), h("dl", { class: "glossary" }, GLOSSARY.map(([t, d]) => [h("dt", {}, t), h("dd", {}, d)])));
}

const DAYS_PER = { days: 1, months: 30.44, years: 365.25 } as const;

/** Every reported doubling time of an agent time horizon, converted to days, with its source date. */
function horizonDoublings(atlas: Atlas): { source: SourceOut; key: string; days: number; ci: [number, number] | null; where: string }[] {
  const out = [];
  for (const source of atlas.sources) {
    for (const law of source.laws) {
      const aboutHorizons = /horizon/i.test(`${law.name} ${law.y.label} ${law.summary}`);
      for (const [key, stat] of Object.entries(law.stats)) {
        const unit = (Object.keys(DAYS_PER) as (keyof typeof DAYS_PER)[]).find((u) => key.includes(u));
        if (!aboutHorizons || !key.includes("doubling") || !unit) continue;
        const f = DAYS_PER[unit];
        out.push({ source, key, days: stat.value * f, ci: stat.ci ? [stat.ci[0] * f, stat.ci[1] * f] as [number, number] : null, where: stat.locator.ref || stat.locator.kind });
      }
    }
  }
  return out.sort((a, b) => a.source.date.localeCompare(b.source.date));
}

function doublingChart(atlas: Atlas): HTMLElement | null {
  const rows = horizonDoublings(atlas);
  if (rows.length < 2) return null;
  const el = h("div", { class: "chart" });
  const traces: Data[] = [
    {
      type: "scatter",
      mode: "markers",
      name: "Reported by the source",
      x: rows.map((r) => r.source.date),
      y: rows.map((r) => r.days),
      error_y: { type: "data", symmetric: false, array: rows.map((r) => (r.ci ? r.ci[1] - r.days : 0)), arrayminus: rows.map((r) => (r.ci ? r.days - r.ci[0] : 0)), color: token("--ink-2"), thickness: 1, width: 3 },
      marker: { size: 11, color: slotColor(atlas.category.get("macro")?.slot ?? 7), line: { color: token("--surface"), width: 1.5 } },
      customdata: rows.map((r) => [escapeHtml(r.source.title), escapeHtml(r.key.replace(/_/g, " ")), escapeHtml(r.where)]),
      hovertemplate: "<b>%{y:.0f} days</b><br>%{customdata[0]}<br>%{customdata[1]} · %{customdata[2]}<extra></extra>",
    },
  ];
  void loadResult<A1Result>("a1_metr.json").then((res) => {
    if (res) {
      const fits = Object.entries(res.fits);
      traces.push({
        type: "scatter",
        mode: "markers",
        name: "Atlas refit of METR's data (A1), by window",
        x: fits.map(() => atlas.meta.build_date),
        y: fits.map(([, f]) => f.doubling_days),
        error_y: { type: "data", symmetric: false, array: fits.map(([, f]) => f.doubling_days_ci[1] - f.doubling_days), arrayminus: fits.map(([, f]) => f.doubling_days - f.doubling_days_ci[0]), color: token("--muted"), thickness: 1, width: 3 },
        marker: { size: 10, symbol: "circle-open", color: token("--ink-2"), line: { width: 2 } },
        customdata: fits.map(([k]) => [escapeHtml(k)]),
        hovertemplate: "<b>%{y:.0f} days</b><br>%{customdata[0]}<extra>atlas refit</extra>",
      });
    }
    void draw(el, traces, baseLayout({ height: 420, xaxis: { type: "date", title: { text: "Date of the estimate" } }, yaxis: { type: "log", title: { text: "Doubling time of the 50% horizon (days)" } } }));
  });
  return h(
    "section",
    { class: "card" },
    h("h2", { style: "margin-top:0" }, "How fast do agent time horizons double?"),
    h("p", {}, "Each marker is a doubling time reported for the length of tasks AI agents complete with even odds, plotted at the date of the estimate. Estimates differ in task suite, window and filters; months are converted to days at 30.44 days per month. Hollow markers are the atlas's own refits of METR's released data for different windows (A1)."),
    el,
  );
}

export function disagreementsView(atlas: Atlas): HTMLElement {
  const pairs = atlas.sources.flatMap((s) => s.disputes.map((d) => ({ from: s, to: atlas.byId.get(d.id), note: d.note })));
  return h(
    "article",
    {},
    h("h1", {}, "Where sources disagree"),
    h("p", { class: "lede" }, "Scaling-law results are revised, replicated and disputed. Each entry links a source to the result it disputes."),
    doublingChart(atlas),
    h("h2", {}, "Disputes between sources"),
    pairs.length
      ? pairs.map((p) =>
          h(
            "section",
            { class: "card", style: "margin-bottom:1rem" },
            h("h3", {}, h("a", { href: `#/source/${p.from.id}` }, `${byline(p.from)} (${p.from.date.slice(0, 4)})`), " disputes ", p.to ? h("a", { href: `#/source/${p.to.id}` }, `${byline(p.to)} (${p.to.date.slice(0, 4)})`) : "an unknown source"),
            h("p", {}, p.note),
          ),
        )
      : h("p", { class: "muted" }, "No disputes recorded yet."),
  );
}
