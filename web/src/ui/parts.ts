// Reusable page parts: equations, badges, quote cards, data tables and stat tiles.
// Global context: every view composes these, so provenance (locators, verification status, license)
// is displayed identically everywhere in the atlas.

import katex from "katex";
import "katex/dist/katex.min.css";
import type { Locator, Quote, SourceOut, VerdictOut } from "../generated/types";
import { csvField, download, h } from "./dom";

/** Render LaTeX with KaTeX (HTML for display plus MathML for screen readers). */
export function tex(latex: string, display = true): HTMLElement {
  const el = h("div", { class: display ? "tex display" : "tex" });
  // KaTeX escapes its input and outputs markup it generated itself (https://katex.org/docs/security).
  el.innerHTML = katex.renderToString(latex, { displayMode: display, output: "htmlAndMathml", throwOnError: false, trust: false });
  return el;
}

/** "Eq. (10), Sec. 3.3 · p. 4" from a locator. */
export function locatorText(loc: Locator): string {
  const kind = loc.kind === "text" ? "text" : loc.kind;
  return [loc.ref || kind, loc.page ? `p. ${loc.page}` : ""].filter(Boolean).join(" · ");
}

/** Link to a locator: arXiv HTML deep link when an anchor exists, else the source URL. */
export function locatorLink(source: SourceOut, loc: Locator): HTMLElement {
  const base = source.arxiv_id ? `https://arxiv.org/html/${source.arxiv_id}${source.arxiv_version ? "v" + source.arxiv_version : ""}` : source.url;
  return h("a", { href: loc.anchor ? `${base}${loc.anchor}` : base, target: "_blank", rel: "noopener" }, locatorText(loc));
}

const VERDICT_TEXT: Record<string, [string, string]> = {
  verbatim: ["ok", "quote found verbatim"],
  near: ["near", "quote found (near-verbatim)"],
  found: ["ok", "found in source text"],
  weak: ["warn", "common number, no describing words nearby (weak)"],
  manual: ["manual", "checked by hand (not found by the script)"],
  fail: ["fail", "verification failed"],
  missing: ["missing", "not yet verified"],
};

/** Verification badge for one checked item. */
export function verdictBadge(v: VerdictOut | undefined): HTMLElement {
  const [cls, text] = VERDICT_TEXT[v?.status ?? "missing"];
  const when = v?.verified_at ? ` on ${v.verified_at.slice(0, 10)} via ${v.method}` : "";
  // For small whole numbers the verifier stores the source text around the best match as evidence.
  const title = `${text}${when}${v?.context ? `
Source context: …${v.context}…` : ""}`;
  return h("span", { class: `badge ${cls}`, title }, text);
}

/** A badge with a colored dot (chapters) or plain text. */
export function badge(text: string, color?: string, title?: string): HTMLElement {
  return h("span", { class: "badge", title: title ?? text }, color ? h("span", { class: "dot", style: `background:${color}` }) : null, text);
}

/** Quote card with attribution, locator link and verification badge. */
export function quoteCard(source: SourceOut, quote: Quote, index: number): HTMLElement {
  return h(
    "blockquote",
    { class: "quote" },
    h("p", {}, `“${quote.text}”`),
    h(
      "footer",
      {},
      `${source.authors.length > 1 ? source.authors[0] + " et al." : source.authors[0]}, ${source.date.slice(0, 4)} · `,
      locatorLink(source, quote.locator),
      " ",
      verdictBadge(source.verification[`quotes.${index}`]),
    ),
  );
}

/** A data table with a CSV download button. `rows` are arrays aligned with `columns`. */
export function dataTable(columns: string[], rows: (string | number)[][], filename: string): HTMLElement {
  const table = h(
    "table",
    { class: "data" },
    h("thead", {}, h("tr", {}, columns.map((c) => h("th", { scope: "col" }, c)))),
    h("tbody", {}, rows.map((r) => h("tr", {}, r.map((cell) => h("td", {}, String(cell)))))),
  );
  const csv = [columns, ...rows].map((r) => r.map(csvField).join(",")).join("\n");
  return h(
    "div",
    {},
    h("div", { class: "table-wrap" }, table),
    h("p", {}, h("button", { class: "btn", type: "button", onclick: () => download(filename, csv) }, "Download CSV")),
  );
}

/** Stat tile: label, value and an optional sub-line (dataviz stat-tile contract). */
export function statTile(label: string, value: string, sub?: string | Node): HTMLElement {
  return h("div", { class: "card stat" }, h("span", { class: "label" }, label), h("span", { class: "value" }, value), sub ? h("span", { class: "sub" }, sub) : null);
}
