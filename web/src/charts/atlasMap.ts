// The atlas map: every source as a marker by publication date in its chapter's lane.
// Global context: home-page overview. Position (lane) and color both encode the chapter, so the
// eight colors are never the only identity cue (dataviz rule for scatters with >3 series). Marker
// shape encodes claim strength; size encodes tier. Clicking a marker opens the source page.

import type { Data, PlotMouseEvent } from "plotly.js";
import type { Atlas } from "../data";
import { byline } from "../data";
import { baseLayout, draw } from "../lib/plot";
import { slotColor, token } from "../theme";
import { escapeHtml, h } from "../ui/dom";

const SYMBOL: Record<string, string> = { law: "circle", trend: "diamond", observation: "square" };

/** Deterministic jitter in [-0.28, 0.28] so markers in one lane overlap less. */
function jitter(id: string): number {
  let hash = 0;
  for (const c of id) hash = (hash * 31 + c.charCodeAt(0)) >>> 0;
  return ((hash % 1000) / 1000 - 0.5) * 0.56;
}

export function atlasMap(atlas: Atlas): HTMLElement {
  const el = h("div", { class: "chart", role: "img", "aria-label": "Timeline of all sources in the atlas by publication date and chapter" });
  const lanes = atlas.categories;
  const traces: Data[] = lanes.map((cat, lane) => {
    const sources = atlas.sources.filter((s) => s.categories[0] === cat.id);
    return {
      type: "scatter",
      mode: "markers",
      name: cat.title,
      x: sources.map((s) => s.date),
      y: sources.map((s) => lanes.length - 1 - lane + jitter(s.id)),
      customdata: sources.map((s) => [s.id, escapeHtml(s.title), escapeHtml(`${byline(s)} · ${s.org} · ${s.date}`), escapeHtml(s.quotes[0]?.text ?? ""), s.claim_strength]),
      hovertemplate: "<b>%{customdata[1]}</b><br>%{customdata[2]}<br><i>“%{customdata[3]}”</i><br>%{customdata[4]} · click to open<extra></extra>",
      marker: {
        color: slotColor(cat.slot),
        symbol: sources.map((s) => SYMBOL[s.claim_strength]),
        size: sources.map((s) => (s.tier === "featured" ? 13 : 9)),
        line: { color: token("--surface"), width: 1.5 },
      },
    } satisfies Data;
  });
  const layout = baseLayout({
    height: 460,
    margin: { l: 190, r: 20, t: 10, b: 50 },
    showlegend: false,
    xaxis: { type: "date", title: { text: "Publication date" } },
    yaxis: {
      tickvals: lanes.map((_, i) => lanes.length - 1 - i),
      ticktext: lanes.map((c) => c.title),
      range: [-0.6, lanes.length - 0.4],
      showgrid: true,
      zeroline: false,
      tickfont: { color: token("--ink-2"), size: 12 },
    },
  });
  requestAnimationFrame(() => {
    void draw(el, traces, layout).then(() => {
      (el as unknown as { on: (ev: string, cb: (e: PlotMouseEvent) => void) => void }).on("plotly_click", (e) => {
        const id = (e.points[0]?.customdata as unknown as string[] | undefined)?.[0];
        if (id) location.hash = `#/source/${id}`;
      });
    });
  });
  return el;
}
