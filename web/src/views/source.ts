// Source page: one paper, post or dataset with all its laws, quotes, caveats and disputes.
// Global context: route #/source/<id>. Laws of the same source that share a functional form and
// axes (e.g. ScaleRL's recipe variants) are also drawn together in one overlay chart, colored by
// fixed palette slots so a variant keeps its color when others are toggled (dataviz rule).

import type { Data } from "plotly.js";
import { lawCard, lawLayout, lawTraces } from "../charts/lawChart";
import type { Atlas } from "../data";
import { byline, sourceSlot, verificationSummary } from "../data";
import type { Law, SourceOut } from "../generated/types";
import { defaultInputs } from "../lib/lawModel";
import { draw } from "../lib/plot";
import { slotColor } from "../theme";
import { h } from "../ui/dom";
import { badge, quoteCard } from "../ui/parts";

const MAX_SERIES = 8; // dataviz: never a ninth categorical hue

/** Groups of >= 2 laws sharing form, x unit and y unit. */
function overlayGroups(source: SourceOut): Law[][] {
  const groups = new Map<string, Law[]>();
  for (const law of source.laws) {
    if (!law.form) continue;
    const key = `${law.form}|${law.x.unit}|${law.y.unit}|${law.x.symbol}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key)!.push(law);
  }
  return [...groups.values()].filter((g) => g.length >= 2);
}

function overlayCard(laws: Law[]): HTMLElement {
  const chart = h("div", { class: "chart" });
  const visible = new Set(laws.slice(0, MAX_SERIES).map((l) => l.id));
  const inputs = defaultInputs(laws[0]);
  const note = h("p", { class: "small muted" });
  const redraw = () => {
    const traces: Data[] = [];
    laws.forEach((law, i) => {
      if (!visible.has(law.id)) return;
      traces.push(...lawTraces(law, inputs, slotColor((i % MAX_SERIES) + 1), { name: law.name }));
    });
    const base = { ...laws[0], x: { ...laws[0].x, fit_range: null } };
    void draw(chart, traces, lawLayout(base, { x: laws[0].x.scale, y: laws[0].y.scale }, 420));
    note.textContent = laws.length > MAX_SERIES ? `At most ${MAX_SERIES} curves are drawn at once; tick boxes to choose.` : "";
  };
  const boxes = laws.map((law, i) => {
    const box = h("input", { type: "checkbox", checked: visible.has(law.id) }) as HTMLInputElement;
    box.addEventListener("change", () => {
      if (box.checked && visible.size >= MAX_SERIES) {
        box.checked = false;
        return;
      }
      if (box.checked) visible.add(law.id);
      else visible.delete(law.id);
      redraw();
    });
    return h("label", { class: "small", style: "margin-right:1rem;white-space:nowrap" }, box, " ", h("span", { class: "line-key", style: `border-color:${slotColor((i % MAX_SERIES) + 1)}` }), law.name);
  });
  requestAnimationFrame(redraw);
  return h(
    "section",
    { class: "card" },
    h("h3", {}, "Compare the curves in this source"),
    h("p", { class: "small" }, "Each curve uses the constants the source reports for that variant. Inputs the source does not report are set to the same defaults for every curve."),
    h("div", {}, boxes),
    note,
    chart,
  );
}

/** Sources that dispute this one (reverse links). */
function disputedBy(atlas: Atlas, source: SourceOut): SourceOut[] {
  return atlas.sources.filter((s) => s.disputes.some((d) => d.id === source.id));
}

function sourceLink(atlas: Atlas, id: string): HTMLElement | string {
  if (id === "self") return "the source itself";
  const s = atlas.byId.get(id);
  return s ? h("a", { href: `#/source/${s.id}` }, `${byline(s)} (${s.date.slice(0, 4)})`) : id;
}

export function sourceView(atlas: Atlas, id: string, focusLaw?: string): HTMLElement {
  const source = atlas.byId.get(id);
  if (!source) return h("div", {}, h("h1", {}, "Not found"), h("p", {}, `No source with id ${id}.`));
  const slot = sourceSlot(atlas, source);
  const ver = verificationSummary(source);
  const reverse = disputedBy(atlas, source);
  const view = h(
    "article",
    {},
    h("p", { class: "small" }, h("a", { href: `#/chapter/${source.categories[0]}` }, `← ${atlas.category.get(source.categories[0])?.title}`)),
    h("h1", {}, source.title),
    h("p", { class: "muted" }, `${source.authors.slice(0, 6).join(", ")}${source.authors.length > 6 ? ", et al." : ""} · ${source.org} · ${source.date}`),
    h(
      "div",
      { class: "badges" },
      source.categories.map((c) => badge(atlas.category.get(c)?.title ?? c, slotColor(atlas.category.get(c)?.slot ?? slot))),
      badge(source.type),
      badge(source.claim_strength, undefined, "law: fitted functional form · trend: measured trend · observation: quantitative finding"),
      badge(source.tier),
      badge(source.license, undefined, source.license_note || "License of the source text; quotes follow the atlas quote policy"),
      ver.total ? h("span", { class: `badge ${ver.pass === ver.total ? "ok" : "warn"}`, title: "Quotes, constants and tabulated points found in the source text. Their meaning (symbol, unit, axis, sign) is not machine-checked." }, `${ver.pass}/${ver.total} items found in source`) : null,
      source.vendor_reported ? h("span", { class: "badge warn", title: "Claims made by the developer about its own system, not independently reproduced" }, "vendor-reported") : null,
      source.post_cutoff ? h("span", { class: "badge warn", title: "Published after the curator model's knowledge cutoff (June 2026); verified by fetching the source only" }, "post-cutoff: fetch-verified") : null,
    ),
    h(
      "p",
      { class: "small" },
      h("a", { href: source.url, target: "_blank", rel: "noopener" }, "Open the source"),
      source.arxiv_id ? [" · ", h("a", { href: `https://arxiv.org/abs/${source.arxiv_id}v${source.arxiv_version ?? 1}`, target: "_blank", rel: "noopener" }, `arXiv:${source.arxiv_id}v${source.arxiv_version ?? 1}`)] : null,
      source.archive_url ? [" · ", h("a", { href: source.archive_url, target: "_blank", rel: "noopener" }, "archived copy")] : null,
      ` · accessed ${source.accessed}`,
    ),
    source.quotes.map((q, i) => quoteCard(source, q, i)),
    h("h2", {}, "In plain language"),
    h("p", { class: "lede" }, source.explain.layman),
    h("h2", {}, "For experts"),
    h("p", {}, source.explain.expert),
    reverse.length || source.disputes.length
      ? h(
          "div",
          { class: "callout" },
          h("strong", {}, "Disputed results. "),
          source.disputes.map((d) => h("p", { class: "small" }, "This source disputes ", sourceLink(atlas, d.id), `: ${d.note}`)),
          reverse.map((r) => h("p", { class: "small" }, "Disputed by ", sourceLink(atlas, r.id), `: ${r.disputes.find((d) => d.id === source.id)?.note ?? ""}`)),
        )
      : null,
    overlayGroups(source).map(overlayCard),
    source.laws.length ? h("h2", {}, source.laws.length === 1 ? "The law" : `The ${source.laws.length} laws and measurements`) : null,
    source.laws.map((law) => lawCard(atlas, source, law)),
    source.caveats.length ? [h("h2", {}, "Caveats"), h("ul", {}, source.caveats.map((c) => h("li", {}, c.text, " ", h("span", { class: "small muted" }, "(", c.cites.map((id, i) => [i ? ", " : "", sourceLink(atlas, id)]), ")"))))] : null,
    h("h2", {}, "Cite"),
    h("pre", {}, source.bibtex),
    h("button", { class: "btn", type: "button", onclick: () => void navigator.clipboard?.writeText(source.bibtex) }, "Copy BibTeX"),
  );
  if (focusLaw) requestAnimationFrame(() => document.getElementById(`law-${focusLaw}`)?.scrollIntoView({ behavior: "smooth" }));
  return view;
}
