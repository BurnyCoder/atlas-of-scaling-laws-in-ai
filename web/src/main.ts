// Entry point: load the atlas, set up the theme, and route hash URLs to views.
// Global context: a static single-page app. Routes:
//   #/                 home (atlas map, chapters, primer)
//   #/overview         the most important laws on one page (data/overview.yaml)
//   #/chapters         chapter index          #/chapter/<id>    one chapter
//   #/source/<id>      one source (optional ?law=<law-id> scrolls to a law)
//   #/tools            tools index            #/tools/<id>      one tool
//   #/sources          sources table          #/disagreements   disputes
//   #/methodology      how numbers are grounded                #/glossary        terms
import "./styles.css";
import { loadAtlas, type Atlas } from "./data";
import { purgeAll } from "./lib/plot";
import { initTheme } from "./theme";
import { h } from "./ui/dom";
import { chapterView, chaptersView } from "./views/chapter";
import { homeView } from "./views/home";
import { overviewView } from "./views/overview";
import { disagreementsView, glossaryView, methodologyView } from "./views/pages";
import { sourcesView } from "./views/sources";
import { sourceView } from "./views/source";
import { toolsView } from "./views/tools";

const main = document.getElementById("main")!;

function route(atlas: Atlas): HTMLElement {
  const [path, query] = location.hash.replace(/^#/, "").split("?");
  const parts = path.split("/").filter(Boolean);
  const params = new URLSearchParams(query ?? "");
  switch (parts[0]) {
    case undefined:
      return homeView(atlas);
    case "overview":
      return overviewView(atlas);
    case "chapters":
      return chaptersView(atlas);
    case "chapter":
      return chapterView(atlas, parts[1] ?? "");
    case "source":
      return sourceView(atlas, parts[1] ?? "", params.get("law") ?? undefined);
    case "tools":
      return toolsView(atlas, parts[1]);
    case "sources":
      return sourcesView(atlas);
    case "disagreements":
      return disagreementsView(atlas);
    case "methodology":
      return methodologyView(atlas);
    case "glossary":
      return glossaryView();
    default:
      return h("div", {}, h("h1", {}, "Page not found"), h("p", {}, h("a", { href: "#/" }, "Back to the atlas")));
  }
}

function markNav(): void {
  const first = location.hash.split("/")[1] ?? "";
  for (const a of document.querySelectorAll<HTMLAnchorElement>(".site-header nav a")) {
    const target = a.getAttribute("href")!.split("/")[1] ?? "";
    a.toggleAttribute("aria-current", target === first || (target === "chapters" && first === "chapter"));
    if (a.hasAttribute("aria-current")) a.setAttribute("aria-current", "page");
  }
}

function footer(atlas: Atlas): void {
  const m = atlas.meta;
  document.getElementById("footer")!.replaceChildren(
    h(
      "p",
      {},
      `Atlas v${m.atlas_version} · build ${m.build_date} · commit ${m.git_sha} · `,
      h("a", { href: "https://github.com/BurnyCoder/atlas-of-scaling-laws-in-ai" }, "code and data on GitHub"),
      " · curated by Libor “Burny” Burian · data CC BY 4.0, code MIT · quotes remain the copyright of their authors.",
    ),
    h("p", {}, "Trend data from Epoch AI (epoch.ai, CC BY 4.0) and METR (metr.org, CC BY 4.0)."),
  );
}

async function render(atlas: Atlas): Promise<void> {
  await purgeAll();
  main.replaceChildren(route(atlas));
  markNav();
  if (!location.hash.includes("law=")) window.scrollTo(0, 0);
}

async function start(): Promise<void> {
  try {
    const atlas = await loadAtlas();
    footer(atlas);
    initTheme(document.getElementById("theme-toggle"), () => void render(atlas));
    window.addEventListener("hashchange", () => void render(atlas));
    await render(atlas);
  } catch (error) {
    main.replaceChildren(h("p", {}, `Could not load the atlas data: ${String(error)}`));
  }
}

void start();
