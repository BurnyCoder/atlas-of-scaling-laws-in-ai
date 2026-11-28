// Types and loader for the pre-registered reproductions (results/a1_metr.json, results/a2_epoch.json).
// Global context: `uv run atlas derive all` writes these files; `atlas build` copies them to
// web/public/data/results/ so tools can draw our refits next to the published estimates.

export interface FitLine {
  y_0: number;
  t_0: number;
  T_d: number; // years per doubling (exponential_doubling form, t in decimal years)
}

export interface A1Fit {
  config: Record<string, unknown>;
  n: number;
  doubling_days: number;
  doubling_days_ci: [number, number];
  line: FitLine;
  models: string[];
}

export interface A1Result {
  data_sha256: string;
  method: string;
  metr_stored_estimates_days: { from_2023_on: { point_estimate: number; ci_low: number; ci_high: number }; all_time_stitched: { point_estimate: number } };
  fits: Record<string, A1Fit>;
  reproduction: { our_days: number; metr_days: number; metr_ci_days: [number, number]; within_metr_ci: boolean; verdict: string; note: string };
}

export interface A2Fit {
  config: Record<string, unknown>;
  n: number;
  growth_per_year: number;
  growth_per_year_ci: [number, number];
  doubling_months: number;
  line: FitLine;
}

export interface A2Result {
  data_sha256: string;
  method: string;
  published: { growth_per_year: number; ci90: [number, number] };
  published_source: string;
  fits: Record<string, A2Fit>;
  reproduction: { our_growth: number; within_published_ci: boolean; verdict: string; note: string };
}

const cache = new Map<string, Promise<unknown>>();

/** Fetch one results file (null if it does not exist yet). */
export function loadResult<T>(name: string): Promise<T | null> {
  if (!cache.has(name)) {
    cache.set(name, fetch(`${import.meta.env.BASE_URL}data/results/${name}`).then((r) => (r.ok ? r.json() : null)).catch(() => null));
  }
  return cache.get(name) as Promise<T | null>;
}

/** Evaluate a fitted exponential trend at decimal year t. */
export function trendAt(line: FitLine, t: number): number {
  return line.y_0 * 2 ** ((t - line.t_0) / line.T_d);
}

/** results/r1_review.json: error rate of the adversarial review's random sample (review M7). */
export interface ReviewShare {
  sources: string[];
  count: number;
  share: number;
  ci95: [number, number];
}

export interface ReviewResult {
  review: string;
  population: number;
  sample_size: number;
  critical_or_major: ReviewShare;
  any_severity: ReviewShare;
}
