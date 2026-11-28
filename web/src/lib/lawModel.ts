// Pure computations behind every law chart (no DOM, unit-tested in tests/lawModel.test.ts).
// Global context: a law stores a functional form (generated evaluator in src/generated/forms.ts) plus
// constants from its source. To draw it we sample the form over an x range, split the samples into
// the fitted range (solid) and extrapolation (dashed), and evaluate derived quantities such as the
// compute-optimal allocation of a Chinchilla-type loss.

import { FORMS } from "../generated/forms";
import type { Axis, Law } from "../generated/types";

export interface Segment {
  x: number[];
  y: number[];
  inFit: boolean; // true inside the source's fitted range, false for extrapolation
}

/** Constants of a law as plain numbers. */
export function paramValues(law: Law): Record<string, number> {
  return Object.fromEntries(Object.entries(law.params).map(([k, p]) => [k, p.value]));
}

/** Default value for every non-x input (slider defaults stored with the law). */
export function defaultInputs(law: Law): Record<string, number> {
  return Object.fromEntries(Object.entries(law.other_inputs).map(([k, a]) => [k, a.default ?? 1]));
}

/** n values evenly spaced on a linear or log scale between lo and hi (inclusive). */
export function grid(lo: number, hi: number, n: number, scale: Axis["scale"]): number[] {
  if (scale === "log") {
    const a = Math.log10(lo), b = Math.log10(hi);
    return Array.from({ length: n }, (_, i) => 10 ** (a + ((b - a) * i) / (n - 1)));
  }
  return Array.from({ length: n }, (_, i) => lo + ((hi - lo) * i) / (n - 1));
}

/**
 * The x range to draw: the fitted range widened by `pad` decades on each side (log axes) or by a
 * fraction of its width (linear), so extrapolation is visible; else the extent of the points.
 */
export function plotRange(law: Law, pad = 1): [number, number] | null {
  if (law.x.plot_range) return law.x.plot_range; // explicit display range (not a claim of the source)
  const fr = law.x.fit_range;
  const xs = law.points.map((p) => p.x);
  let lo: number, hi: number;
  if (fr) [lo, hi] = fr;
  else if (xs.length) [lo, hi] = [Math.min(...xs), Math.max(...xs)];
  else if (law.form && law.x.symbol) {
    const ref = Object.values(law.other_inputs)[0]?.default ?? 1;
    [lo, hi] = [ref / 1e3, ref * 1e3];
  } else return null;
  if (law.x.scale === "log") return [lo / 10 ** pad, hi * 10 ** pad];
  const w = hi - lo || Math.abs(lo) || 1;
  return [lo - 0.1 * pad * w, hi + 0.1 * pad * w];
}

/** Evaluate a law's form at one x with the given other inputs. */
export function evaluate(law: Law, x: number, inputs: Record<string, number>): number {
  const form = law.form ? FORMS[law.form] : undefined;
  if (!form || !law.x.symbol) return NaN;
  return form.f({ ...paramValues(law), ...inputs, [law.x.symbol]: x });
}

/** Sample the law's curve over [lo, hi] and split it into fitted and extrapolated segments. */
export function curveSegments(law: Law, lo: number, hi: number, inputs: Record<string, number>, n = 240): Segment[] {
  const xs = grid(lo, hi, n, law.x.scale);
  const fr = law.x.fit_range;
  const segments: Segment[] = [];
  for (const x of xs) {
    const y = evaluate(law, x, inputs);
    if (!Number.isFinite(y)) continue;
    const inFit = fr ? x >= fr[0] && x <= fr[1] : true;
    const last = segments[segments.length - 1];
    if (!last || last.inFit !== inFit) {
      // Start a new segment; repeat the boundary point so solid and dashed parts touch.
      segments.push(last ? { x: [last.x[last.x.length - 1]], y: [last.y[last.y.length - 1]], inFit } : { x: [], y: [], inFit });
    }
    segments[segments.length - 1].x.push(x);
    segments[segments.length - 1].y.push(y);
  }
  return segments;
}

/** Orders of magnitude by which `value` lies outside a fitted range (0 if inside). */
export function decadesOutside(value: number, range: [number, number] | null | undefined): number {
  if (!range || value <= 0) return 0;
  if (value < range[0]) return Math.log10(range[0] / value);
  if (value > range[1]) return Math.log10(value / range[1]);
  return 0;
}

export interface Allocation {
  N: number;
  D: number;
  tokensPerParam: number;
  loss: number;
}

/**
 * Compute-optimal allocation for L = E + A/N^alpha + B/D^beta under C = 6ND
 * (Hoffmann et al. 2022, Eq. 4): N_opt = G (C/6)^a, D_opt = G^-1 (C/6)^b, with
 * G = (alpha A / (beta B))^(1/(alpha+beta)), a = beta/(alpha+beta), b = alpha/(alpha+beta).
 */
export function chinchillaOptimum(p: Record<string, number>, C: number): Allocation {
  const { E, A, B, alpha, beta } = p;
  const G = ((alpha * A) / (beta * B)) ** (1 / (alpha + beta));
  const a = beta / (alpha + beta), b = alpha / (alpha + beta);
  const N = G * (C / 6) ** a;
  const D = (C / 6) ** b / G;
  return { N, D, tokensPerParam: D / N, loss: E + A / N ** alpha + B / D ** beta };
}
