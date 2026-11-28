// Tools (#/tools, #/tools/<id>): cross-source comparisons computed from the curated constants.
// Global context: each tool lives in src/tools/ and combines laws or datasets from several sources;
// every line is derived from verified constants, tabulated points or released data, and the
// derivation is stated next to the chart.

import type { Atlas } from "../data";
import { computeOptimalTool } from "../tools/computeOptimal";
import { exponentAtlasTool, rlMapTool } from "../tools/exponents";
import { computeTrendsTool, timeHorizonsTool } from "../tools/trends";
import { h } from "../ui/dom";

interface ToolDef {
  id: string;
  title: string;
  description: string;
  render: (atlas: Atlas) => HTMLElement;
}

export const TOOLS: ToolDef[] = [
  { id: "compute-optimal", title: "Compute-optimal allocation", description: "How many training tokens per parameter each published loss fit recommends at a given compute budget, with a calculator.", render: computeOptimalTool },
  { id: "time-horizons", title: "Agent time horizons", description: "METR's measured task lengths over time, with the atlas's refit of the doubling time for different windows (reproduction A1).", render: timeHorizonsTool },
  { id: "compute-trends", title: "Training compute over time", description: "Epoch AI's notable models and the atlas's refit of the growth rate of training compute (reproduction A2).", render: computeTrendsTool },
  { id: "exponents", title: "Exponent atlas", description: "Every fitted exponent in the atlas, in separate panels by kind and resource, with reported uncertainty.", render: exponentAtlasTool },
  { id: "rl-map", title: "RL curves: ceiling vs efficiency", description: "Fitted RL compute curves placed by asymptote and midpoint compute.", render: rlMapTool },
];

export function toolsView(atlas: Atlas, id?: string): HTMLElement {
  const tool = TOOLS.find((t) => t.id === id);
  if (tool) return h("div", {}, h("p", { class: "small" }, h("a", { href: "#/tools" }, "← Tools")), h("h1", {}, tool.title), tool.render(atlas));
  return h(
    "div",
    {},
    h("h1", {}, "Tools"),
    h("p", { class: "lede" }, "Interactive comparisons across sources, computed from the verified constants and released data."),
    h("div", { class: "grid cols-3" }, TOOLS.map((t) => h("a", { class: "card link-card", href: `#/tools/${t.id}`, style: "text-decoration:none" }, h("h3", {}, t.title), h("p", { class: "small" }, t.description)))),
  );
}
