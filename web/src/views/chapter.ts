// Chapter pages (#/chapter/<id>) and the chapter index (#/chapters).
// Global context: a chapter lists its sources, featured first, each with its key quote, so readers can
// scan a subfield before opening the interactive law explorers.

import type { Atlas } from "../data";
import { byline, verificationSummary } from "../data";
import type { SourceOut } from "../generated/types";
import { slotColor } from "../theme";
import { h } from "../ui/dom";
import { badge } from "../ui/parts";

function sourceCard(atlas: Atlas, s: SourceOut): HTMLElement {
  const v = verificationSummary(s);
  return h(
    "article",
    { class: "card" },
    h("h3", {}, h("a", { href: `#/source/${s.id}` }, s.title)),
    h("p", { class: "small muted" }, `${byline(s)} · ${s.org} · ${s.date}`),
    h(
      "div",
      { class: "badges" },
      badge(s.claim_strength),
      s.tier === "featured" ? badge("featured") : null,
      s.laws.length ? badge(`${s.laws.length} ${s.laws.length === 1 ? "law" : "laws"}`) : null,
      v.total ? h("span", { class: `badge ${v.pass === v.total ? "ok" : "warn"}` }, `${v.pass}/${v.total} found in source`) : null,
      s.vendor_reported ? h("span", { class: "badge warn" }, "vendor-reported") : null,
      s.categories.slice(1).map((c) => badge(atlas.category.get(c)?.title ?? c, slotColor(atlas.category.get(c)?.slot ?? 1))),
    ),
    s.quotes[0] ? h("p", { class: "small" }, `“${s.quotes[0].text}”`) : null,
  );
}

export function chapterView(atlas: Atlas, id: string): HTMLElement {
  const cat = atlas.category.get(id);
  if (!cat) return h("p", {}, `Unknown chapter ${id}.`);
  const sources = [...(atlas.byCategory.get(id) ?? [])].sort((a, b) => (a.tier === b.tier ? b.date.localeCompare(a.date) : a.tier === "featured" ? -1 : 1));
  return h(
    "div",
    {},
    h("div", { class: "chapter-head" }, h("span", { class: "swatch", style: `background:${slotColor(cat.slot)}` }), h("h1", {}, cat.title)),
    h("p", { class: "lede" }, cat.description),
    sources.length ? h("div", { class: "grid cols-3" }, sources.map((s) => sourceCard(atlas, s))) : h("p", { class: "muted" }, "No sources in this chapter yet."),
  );
}

export function chaptersView(atlas: Atlas): HTMLElement {
  return h(
    "div",
    {},
    h("h1", {}, "Chapters"),
    atlas.categories.map((c) =>
      h(
        "section",
        {},
        h("h2", {}, h("span", { class: "swatch", style: `background:${slotColor(c.slot)}` }), h("a", { href: `#/chapter/${c.id}` }, c.title)),
        h("p", {}, c.description),
        h("ul", {}, (atlas.byCategory.get(c.id) ?? []).map((s) => h("li", {}, h("a", { href: `#/source/${s.id}` }, s.title), h("span", { class: "muted small" }, ` · ${byline(s)}, ${s.date.slice(0, 4)}`)))),
      ),
    ),
  );
}
