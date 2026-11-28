// Loading and indexing of the exported atlas (web/public/data/atlas.json).
// Global context: `uv run atlas build` writes atlas.json after validation and verification; the site
// treats it as read-only data. Types come from src/generated/types.ts, generated from the same
// pydantic schema, so field names cannot drift between pipeline and site.

import type { AtlasOut, CategoryOut, Law, SourceOut } from "./generated/types";

export interface Atlas extends AtlasOut {
  byId: Map<string, SourceOut>;
  byCategory: Map<string, SourceOut[]>;
  category: Map<string, CategoryOut>;
}

let cache: Atlas | null = null;

/** Fetch and index atlas.json once per page load. */
export async function loadAtlas(): Promise<Atlas> {
  if (cache) return cache;
  const response = await fetch(`${import.meta.env.BASE_URL}data/atlas.json`);
  if (!response.ok) throw new Error(`atlas.json: HTTP ${response.status}`);
  const raw = (await response.json()) as AtlasOut;
  const byId = new Map(raw.sources.map((s) => [s.id, s]));
  const byCategory = new Map<string, SourceOut[]>();
  for (const c of raw.categories) byCategory.set(c.id, []);
  for (const s of raw.sources) for (const c of s.categories) byCategory.get(c)?.push(s);
  cache = { ...raw, byId, byCategory, category: new Map(raw.categories.map((c) => [c.id, c])) };
  return cache;
}

/** Palette slot of a source's primary chapter. */
export function sourceSlot(atlas: Atlas, source: SourceOut): number {
  return atlas.category.get(source.categories[0])?.slot ?? 1;
}

/** Verification summary of a source: how many checked items pass. */
export function verificationSummary(source: SourceOut): { pass: number; total: number } {
  const statuses = Object.values(source.verification).map((v) => v.status);
  const pass = statuses.filter((s) => ["verbatim", "near", "found", "weak", "manual"].includes(s)).length;
  return { pass, total: statuses.length };
}

/** Index of a law inside its source (for verification paths like "laws.0.params.alpha"). */
export function lawIndex(source: SourceOut, law: Law): number {
  return source.laws.findIndex((l) => l.id === law.id);
}

/** Human label for the first author list: "Hoffmann et al." or the organisation for blogs. */
export function byline(source: SourceOut): string {
  const first = source.authors[0];
  if (source.authors.length === 1) return first;
  const last = first.split(" ").slice(-1)[0];
  return `${last} et al.`;
}
