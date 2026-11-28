// Axis helpers and input sliders shared by the law explorer (charts/lawChart.ts) and the overview
// tiles (charts/lawTile.ts).
// Global context: a law's functional form may have inputs besides the x axis (e.g. training tokens D
// when x is parameters N). Each gets a slider whose domain is its fitted range widened by a decade,
// on a log scale when the axis is logarithmic; values outside the fitted range are flagged as
// extrapolation by the callers.

import type { Axis, Law } from "../generated/types";
import { fmt, fmtYear } from "../lib/format";
import { h } from "./dom";

/** Axis title with its unit, unless the label already contains it. */
export function axisTitle(axis: Axis): string {
  // Skip the unit when the label already states it, including "(relative)" vs "relative to reference".
  const redundant = axis.label.includes(axis.unit) || (axis.unit.startsWith("relative") && axis.label.includes("relative"));
  return axis.unit && !redundant ? `${axis.label} (${axis.unit})` : axis.label;
}

/** Format an x value for display (decimal years become month and year). */
export function fmtX(axis: Axis, x: number): string {
  return axis.unit === "year" ? fmtYear(x) : fmt(x);
}

/** Slider domain for a non-x input: its fitted range widened by a decade, or a range around its default. */
export function sliderDomain(axis: Axis): [number, number] {
  const d = axis.default ?? 1;
  if (axis.scale === "log") {
    if (axis.fit_range) return [axis.fit_range[0] / 10, axis.fit_range[1] * 10];
    return [d / 1e3, d * 1e3];
  }
  if (axis.fit_range) return axis.fit_range;
  return d === 0 ? [0, 1] : [Math.min(0, 2 * d), Math.max(0, 2 * d)];
}

/** One labelled range slider per non-x input of `law`; `onChange(key, value)` fires on input. */
export function inputSliders(law: Law, inputs: Record<string, number>, onChange: (key: string, value: number) => void): HTMLElement[] {
  return Object.entries(law.other_inputs).map(([key, axis]) => {
    const [lo, hi] = sliderDomain(axis);
    const toSlider = (v: number) => (axis.scale === "log" ? Math.log10(v) : v);
    const fromSlider = (s: number) => (axis.scale === "log" ? 10 ** s : s);
    const out = h("output", {}, fmt(inputs[key]));
    const input = h("input", { type: "range", min: toSlider(lo), max: toSlider(hi), step: (toSlider(hi) - toSlider(lo)) / 200, value: toSlider(inputs[key]), "aria-label": axis.label });
    input.addEventListener("input", () => {
      inputs[key] = fromSlider(Number(input.value));
      out.textContent = fmt(inputs[key]);
      onChange(key, inputs[key]);
    });
    return h("label", { class: "slider" }, h("span", {}, axisTitle(axis)), input, out);
  });
}
