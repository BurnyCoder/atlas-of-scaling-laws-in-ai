// Static explanatory pages: methodology, glossary and disagreements.
// Global context: methodology explains how every number on the site is grounded (provenance levels,
// verification, digitization, extrapolation); its statistics are computed from atlas.json.

import type { Atlas } from "../data";
import { byline } from "../data";
import { fmt } from "../lib/format";
import { PROVENANCE_STYLE } from "../lib/plot";
import { h } from "../ui/dom";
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

export function disagreementsView(atlas: Atlas): HTMLElement {
  const pairs = atlas.sources.flatMap((s) => s.disputes.map((d) => ({ from: s, to: atlas.byId.get(d.id), note: d.note })));
  return h(
    "article",
    {},
    h("h1", {}, "Where sources disagree"),
    h("p", { class: "lede" }, "Scaling-law results are revised, replicated and disputed. Each entry links a source to the result it disputes."),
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
