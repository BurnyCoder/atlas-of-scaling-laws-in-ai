// Unit tests for curve sampling, fit-range splitting, formatting and compute-optimal allocation.
import { describe, expect, it } from "vitest";
import type { Law } from "../src/generated/types";
import { allocationKind, chinchillaOptimum, curveSegments, decadesOutside, grid, paramValues, plotRange } from "../src/lib/lawModel";
import { fmt } from "../src/lib/format";

const chinchilla: Law = {
  id: "parametric-loss",
  name: "test",
  summary: "",
  form: "chinchilla",
  params: Object.fromEntries(
    Object.entries({ E: 1.69, A: 406.4, B: 410.7, alpha: 0.34, beta: 0.28 }).map(([k, v]) => [
      k,
      { value: v, locator: { kind: "equation", ref: "", page: null, anchor: null }, se: null, ci: null, note: "", manual: null },
    ]),
  ),
  stats: {},
  x: { label: "N", symbol: "N", unit: "", scale: "log", fit_range: [7e7, 1.6e10], plot_range: null, default: null },
  y: { label: "L", symbol: null, unit: "", scale: "linear", fit_range: null, plot_range: null, default: null },
  other_inputs: { D: { label: "D", symbol: null, unit: "", scale: "log", fit_range: null, plot_range: null, default: 1.4e12 } },
  setup: { metric: "", metric_unit: "", eval_set: "", tokenizer: "", param_def: "total", compute_unit: "", flop_convention: "", loss_kind: "total", notes: "" },
  fit_method: "",
  points: [],
  dataset: null,
  notes: "",
};

describe("lawModel", () => {
  it("log grid spans the endpoints", () => {
    const g = grid(1, 1000, 4, "log");
    expect(g.map((v) => Math.round(v))).toEqual([1, 10, 100, 1000]);
  });

  it("plot range pads the fit range by a decade on log axes", () => {
    const [lo, hi] = plotRange(chinchilla)!;
    expect(lo).toBeCloseTo(7e6);
    expect(hi).toBeCloseTo(1.6e11);
  });

  it("splits the curve into extrapolation, fit and extrapolation segments that touch", () => {
    const segs = curveSegments(chinchilla, 7e6, 1.6e11, { D: 1.4e12 }, 120);
    expect(segs.map((s) => s.kind)).toEqual(["extrapolated", "fitted", "extrapolated"]);
    expect(segs[1].x[0]).toBe(segs[0].x[segs[0].x.length - 1]);
    // Loss decreases with N at fixed D.
    const ys = segs.flatMap((s) => s.y);
    expect(ys[0]).toBeGreaterThan(ys[ys.length - 1]);
  });

  it("never marks a curve as fitted when the source states no fitted range (review C2)", () => {
    const noRange: Law = { ...chinchilla, x: { ...chinchilla.x, fit_range: null } };
    const segs = curveSegments(noRange, 7e6, 1.6e11, { D: 1.4e12 }, 60);
    expect(segs.map((s) => s.kind)).toEqual(["unstated"]);
  });

  it("classes a compute-optimal allocation by the fit's N and D ranges (review M1)", () => {
    const withD: Law = { ...chinchilla, other_inputs: { D: { ...chinchilla.other_inputs.D, fit_range: [5e9, 5e11] } } };
    const p = paramValues(withD);
    expect(allocationKind(withD, chinchillaOptimum(p, 1e21))).toBe("fitted");
    expect(allocationKind(withD, chinchillaOptimum(p, 1e27))).toBe("extrapolated");
    // N inside its range but no D range stated: never "fitted".
    expect(allocationKind(chinchilla, chinchillaOptimum(p, 1e21))).toBe("unstated");
  });

  it("measures decades outside the fit range", () => {
    expect(decadesOutside(1.6e12, [7e7, 1.6e10])).toBeCloseTo(2);
    expect(decadesOutside(1e9, [7e7, 1.6e10])).toBe(0);
  });

  it("compute-optimal allocation satisfies C = 6ND and matches Python", () => {
    const opt = chinchillaOptimum({ E: 1.8172, A: 482.01, B: 2085.43, alpha: 0.3478, beta: 0.3658 }, 5.76e23);
    expect(6 * opt.N * opt.D).toBeCloseTo(5.76e23, -20);
    // Python (tests/test_consistency.py) gives N = 7.225e10, D/N = 18.4 for the replication fit.
    expect(opt.N / 1e10).toBeCloseTo(7.225, 2);
    expect(opt.tokensPerParam).toBeCloseTo(18.4, 1);
  });
});

describe("fmt", () => {
  it("uses powers of ten for large values and trims digits", () => {
    expect(fmt(1.4e12)).toBe("1.4 × 10¹²");
    expect(fmt(1e9)).toBe("10⁹");
    expect(fmt(0.34)).toBe("0.34");
    expect(fmt(406.4)).toBe("406.4");
    expect(fmt(-2.5e-4)).toBe("-2.5 × 10⁻⁴");
  });
});
