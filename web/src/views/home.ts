// Home page: what the atlas is, headline counts, the atlas map, chapters, and a scaling-law primer.
// Global context: route #/. Every number shown is computed from atlas.json (never typed by hand).

import { atlasMap } from "../charts/atlasMap";
import { verdictCounts } from "../charts/lawChart";
import type { Atlas } from "../data";
import { baseLayout, draw } from "../lib/plot";
import { slotColor, token } from "../theme";
import { h } from "../ui/dom";
import { statTile } from "../ui/parts";

/** Two small multiples of the same power law: linear axes and log-log axes, driven by one slider. */
function primer(): HTMLElement {
  const lin = h("div", { class: "chart small" });
  const log = h("div", { class: "chart small" });
  const out = h("output", {}, "0.30");
  const input = h("input", { type: "range", min: 0.05, max: 1, step: 0.01, value: 0.3, "aria-label": "exponent alpha" }) as HTMLInputElement;
  const xs = Array.from({ length: 200 }, (_, i) => 10 ** (6 + (6 * i) / 199)); // one million to one trillion
  const redraw = () => {
    const alpha = Number(input.value);
    out.textContent = alpha.toFixed(2);
    const ys = xs.map((x) => (x / 1e6) ** -alpha);
    const trace = { type: "scatter" as const, mode: "lines" as const, x: xs, y: ys, line: { color: slotColor(1), width: 2 }, hovertemplate: "x %{x:.2~s}<br>y %{y:.3~g}<extra></extra>" };
    void draw(lin, [trace], baseLayout({ height: 300, xaxis: { title: { text: "Resource (linear axis)" }, type: "linear" }, yaxis: { title: { text: "Error (linear axis)" }, type: "linear" } }));
    void draw(log, [trace], baseLayout({ height: 300, xaxis: { title: { text: "Resource (log axis)" }, type: "log" }, yaxis: { title: { text: "Error (log axis)" }, type: "log" } }));
  };
  input.addEventListener("input", redraw);
  requestAnimationFrame(redraw);
  return h(
    "section",
    { class: "card" },
    h("h2", { style: "margin-top:0" }, "What is a scaling law?"),
    h("p", {}, "A scaling law describes how a measure of performance changes as one resource grows: parameters, training data, training compute, thinking time, reinforcement-learning compute or the number of agents. Many follow a power law, error ∝ resource^(−α): every multiplication of the resource divides the error by the same factor. On linear axes that looks like a curve with fast-diminishing returns; on log-log axes it is a straight line with slope −α. That is why almost every chart in this atlas has log axes."),
    h("label", { class: "slider" }, h("span", {}, "Exponent α (illustrative)"), input, out),
    h("div", { class: "grid cols-2" }, lin, log),
    h("p", { class: "small muted" }, "Illustration only: the same curve on both panels. Real laws add an irreducible floor, saturate, bend or break; the chapters show which."),
  );
}

export function homeView(atlas: Atlas): HTMLElement {
  const verified = verdictCounts(atlas.sources);
  const nFeatured = atlas.sources.filter((s) => s.tier === "featured").length;
  return h(
    "div",
    {},
    h("h1", {}, "Atlas of Scaling Laws in AI"),
    h(
      "p",
      { class: "lede" },
      "Scaling laws reported across AI research, model releases and blog posts, redrawn from the numbers the authors published. Every quote and constant is checked against its source text, by a script where the text can be searched and by hand where the number sits in an equation image or a figure; every point says where it came from, and every curve is solid only where the source states the data it was fitted on, dashed beyond it and dotted where no range is stated.",
    ),
    h(
      "p",
      {},
      h("a", { class: "btn", href: "#/overview", style: "font-size:1rem;padding:0.45rem 0.9rem;text-decoration:none" }, "See all the most important scaling laws on one page →"),
    ),
    h(
      "div",
      { class: "grid cols-4" },
      statTile("Sources", String(atlas.meta.n_sources), `${nFeatured} featured with full explorers`),
      statTile("Laws and measurements", String(atlas.meta.n_laws)),
      statTile("Found in source", `${verified.found}/${verified.total}`, `quotes, constants and table values the script found in the source text; ${verified.weak} more are weak matches (a common number without describing words nearby) and ${verified.manual} were checked by hand. Meaning was checked only by a review of a sample of sources.`),
      statTile("Plotted points", String(atlas.meta.n_points), "from tables, text, datasets and digitized figures"),
    ),
    h("h2", {}, "The atlas map"),
    h("p", { class: "small" }, "Each marker is a source, placed by publication date in its chapter's lane. Circle: fitted law · diamond: measured trend · square: quantitative observation · large: featured. Click a marker to open it."),
    atlasMap(atlas),
    h("h2", {}, "Chapters"),
    h(
      "div",
      { class: "grid cols-4" },
      atlas.categories.map((c) =>
        h(
          "a",
          { class: "card link-card", href: `#/chapter/${c.id}`, style: "text-decoration:none" },
          h("h3", {}, h("span", { class: "swatch", style: `background:${slotColor(c.slot)}` }), c.title),
          h("p", { class: "small", style: `color:${token("--ink-2")}` }, c.description),
          h("p", { class: "small muted" }, `${atlas.byCategory.get(c.id)?.length ?? 0} sources`),
        ),
      ),
    ),
    h("h2", {}, "Start here"),
    primer(),
  );
}
