// Vite configuration for the atlas website.
// Global context: the site is a static single-page app deployed to GitHub Pages under
// /atlas-of-scaling-laws-in-ai/, so production builds need that base path
// (https://vite.dev/guide/static-deploy.html#github-pages). Vitest reads the `test` block
// (https://vitest.dev/config/).
import { defineConfig } from "vitest/config";

export default defineConfig(({ command }) => ({
  // Dev server serves from "/"; builds use the Pages sub-path unless ATLAS_SITE_BASE overrides it.
  base: command === "build" ? (process.env.ATLAS_SITE_BASE ?? "/atlas-of-scaling-laws-in-ai/") : "/",
  build: {
    target: "es2022",
    // Plotly is large (~1.5 MB minified for the cartesian bundle); it is loaded lazily in its own chunk.
    chunkSizeWarningLimit: 2000,
  },
  test: {
    include: ["tests/**/*.test.ts"],
    environment: "node",
  },
}));
