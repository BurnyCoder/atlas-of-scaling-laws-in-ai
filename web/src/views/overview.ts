// Overview page (#/overview): the most important scaling laws in the atlas on one page.
// Global context: the list and order come from data/overview.yaml (validated at build time); each
// tile is charts/lawTile.ts. Readers can filter by chapter or search, and jump between chapters.
// Charts render lazily as they scroll into view.

import { overviewTile } from "../charts/lawTile";
import type { Atlas } from "../data";
import { slotColor } from "../theme";
import { h } from "../ui/dom";

function legend(): HTMLElement {
  return h(
    "div",
    { class: "callout small" },
    h("strong", {}, "How to read the tiles. "),
    "Most axes are logarithmic, so a power law is a straight line. ",
    h("span", { class: "line-key", style: "border-color:var(--ink-2)" }),
    "solid: the law inside the range it was fitted on · ",
    h("span", { class: "line-key", style: "border-color:var(--ink-2);border-top-style:dashed" }),
    "dashed: extrapolation · ",
    h("span", { class: "line-key", style: "border-color:var(--ink-2);border-top-style:dotted" }),
    "dotted: the source does not state the fitted range · ● number from a table or released dataset · ◆ number from the text · ○ read from a figure (approximate) · shaded band: fitted range. ",
    "Sliders change the inputs a law depends on besides the x axis; the tile warns when a slider leaves the data. Every constant and quote links to where it is stated, and the badge shows how many the script found in the source text, with weak matches and items checked by hand counted separately.",
  );
}

export function overviewView(atlas: Atlas): HTMLElement {
  const groups = atlas.categories
    .map((c) => ({ cat: c, items: atlas.overview.filter((g) => g.chapter === c.id).flatMap((g) => g.items) }))
    .filter((g) => g.items.length);
  const total = groups.reduce((n, g) => n + g.items.length, 0);
  const active = new Set<string>(groups.map((g) => g.cat.id));
  const search = h("input", { type: "search", placeholder: "Search laws, papers, labs", "aria-label": "Search the overview", size: 32 }) as HTMLInputElement;
  const count = h("span", { class: "muted small" });
  const sections: HTMLElement[] = [];

  const apply = () => {
    const q = search.value.toLowerCase().trim();
    let shown = 0;
    for (const section of sections) {
      const on = active.has(section.dataset.chapter ?? "");
      let visible = 0;
      for (const tile of section.querySelectorAll<HTMLElement>(".tile")) {
        const match = on && (!q || (tile.dataset.text ?? "").includes(q));
        tile.hidden = !match;
        visible += Number(match);
      }
      section.hidden = visible === 0;
      shown += visible;
    }
    count.textContent = `${shown} of ${total} tiles`;
  };

  const chips = groups.map(({ cat, items }) => {
    const btn = h("button", { type: "button", class: "chip-toggle", "aria-pressed": "true" }, h("span", { class: "swatch", style: `background:${slotColor(cat.slot)}` }), `${cat.title} (${items.length})`);
    btn.addEventListener("click", () => {
      if (active.has(cat.id)) active.delete(cat.id);
      else active.add(cat.id);
      btn.setAttribute("aria-pressed", String(active.has(cat.id)));
      apply();
    });
    return btn;
  });
  search.addEventListener("input", apply);

  for (const { cat, items } of groups) {
    sections.push(
      h(
        "section",
        { id: `overview-${cat.id}`, "data-chapter": cat.id },
        h("div", { class: "chapter-head" }, h("span", { class: "swatch", style: `background:${slotColor(cat.slot)}` }), h("h2", {}, cat.title)),
        h("p", { class: "muted" }, cat.description, " ", h("a", { href: `#/chapter/${cat.id}` }, "All sources in this chapter →")),
        h("div", { class: "grid cols-2 overview-grid" }, items.map((item) => overviewTile(atlas, item))),
      ),
    );
  }
  const view = h(
    "div",
    {},
    h("h1", {}, "All the scaling laws at a glance"),
    h(
      "p",
      { class: "lede" },
      "The most important scaling laws in the atlas on one page: how AI systems improve with model size, data, training compute, thinking time, reinforcement learning, and the number of cooperating agents. Every curve is redrawn from the constants or data the authors published and is fully interactive: hover for values and sources, use the sliders, switch log and linear axes, and open any tile in its full explorer.",
    ),
    legend(),
    h("div", { class: "filters" }, search, count),
    h("div", { class: "filters" }, chips),
    h("nav", { class: "jump small", "aria-label": "Jump to chapter" }, "Jump to: ", groups.map(({ cat }, i) => [i ? " · " : "", h("a", { href: `#/overview`, onclick: (e: Event) => { e.preventDefault(); document.getElementById(`overview-${cat.id}`)?.scrollIntoView({ behavior: "smooth" }); } }, cat.title)])),
    sections,
  );
  requestAnimationFrame(apply);
  return view;
}
