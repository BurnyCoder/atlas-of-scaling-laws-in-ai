// Sources table (#/sources): searchable, filterable list of every source with verification status
// and BibTeX/CSV export of the filtered rows.

import { checksBadge } from "../charts/lawChart";
import type { Atlas } from "../data";
import { byline } from "../data";
import type { SourceOut } from "../generated/types";
import { slotColor } from "../theme";
import { csvField, download, h } from "../ui/dom";

export function sourcesView(atlas: Atlas): HTMLElement {
  const search = h("input", { type: "search", placeholder: "Search titles, authors, organisations", "aria-label": "Search sources", size: 36 }) as HTMLInputElement;
  const cat = h("select", { "aria-label": "Chapter" }, h("option", { value: "" }, "All chapters"), atlas.categories.map((c) => h("option", { value: c.id }, c.title))) as HTMLSelectElement;
  const tier = h("select", { "aria-label": "Tier" }, h("option", { value: "" }, "All tiers"), h("option", { value: "featured" }, "Featured"), h("option", { value: "catalog" }, "Catalog")) as HTMLSelectElement;
  const tbody = h("tbody");
  const count = h("span", { class: "muted small" });
  let filtered: SourceOut[] = [];

  const render = () => {
    const q = search.value.toLowerCase();
    filtered = atlas.sources.filter(
      (s) =>
        (!cat.value || s.categories.includes(cat.value as SourceOut["categories"][number])) &&
        (!tier.value || s.tier === tier.value) &&
        (!q || [s.title, s.org, ...s.authors].join(" ").toLowerCase().includes(q)),
    );
    count.textContent = `${filtered.length} of ${atlas.sources.length} sources`;
    tbody.replaceChildren(
      ...filtered
        .slice()
        .sort((a, b) => b.date.localeCompare(a.date))
        .map((s) => {
          const c = atlas.category.get(s.categories[0]);
          return h(
            "tr",
            {},
            h("td", {}, h("a", { href: `#/source/${s.id}` }, s.title)),
            h("td", {}, byline(s)),
            h("td", {}, s.org),
            h("td", {}, s.date),
            h("td", {}, h("span", { class: "swatch", style: `background:${slotColor(c?.slot ?? 1)}` }), c?.title ?? ""),
            h("td", {}, s.claim_strength),
            h("td", {}, String(s.laws.length)),
            h("td", {}, checksBadge([s], "") ?? "—"),
            h("td", {}, s.license),
          );
        }),
    );
  };
  for (const el of [search, cat, tier]) el.addEventListener("input", render);
  render();

  const exportBib = () => download("atlas-sources.bib", filtered.map((s) => s.bibtex).join("\n\n"), "application/x-bibtex");
  const exportCsv = () =>
    download(
      "atlas-sources.csv",
      [["id", "title", "authors", "org", "date", "chapter", "claim_strength", "url", "license"], ...filtered.map((s) => [s.id, s.title, s.authors.join("; "), s.org, s.date, s.categories[0], s.claim_strength, s.url, s.license])]
        .map((r) => r.map(csvField).join(","))
        .join("\n"),
    );
  return h(
    "div",
    {},
    h("h1", {}, "Sources"),
    h("p", { class: "lede" }, "Every source in the atlas, with the share of its quotes, constants and table values that the script found in the source text. Weak matches (a common number without describing words nearby) and items checked by hand (manual) are counted separately."),
    h("div", { class: "filters" }, search, cat, tier, count, h("button", { class: "btn", type: "button", onclick: exportBib }, "BibTeX of these rows"), h("button", { class: "btn", type: "button", onclick: exportCsv }, "CSV of these rows")),
    h(
      "div",
      { class: "table-wrap", style: "max-height:none" },
      h("table", { class: "data" }, h("thead", {}, h("tr", {}, ["Title", "Authors", "Organisation", "Date", "Chapter", "Claim", "Laws", "Found in source (weak, manual)", "License"].map((t) => h("th", { scope: "col" }, t)))), tbody),
    ),
  );
}
