// Light/dark theme handling and access to the design tokens defined in styles.css.
// Global context: charts are drawn by Plotly, which needs concrete colors rather than CSS variables,
// so chart code reads the current token values here. The theme toggle overrides the OS setting and is
// remembered in localStorage; on change the current view re-renders so charts pick up the new tokens.

const KEY = "atlas-theme";

/** Current value of a CSS custom property, e.g. token("--ink-1"). */
export function token(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/** Color of a chapter's categorical palette slot (1-8). */
export function slotColor(slot: number): string {
  return token(`--cat-${slot}`);
}

export function isDark(): boolean {
  const forced = document.documentElement.dataset.theme;
  if (forced) return forced === "dark";
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

/** Apply the stored theme and wire the toggle button; `onChange` re-renders the current view. */
export function initTheme(button: HTMLElement | null, onChange: () => void): void {
  const stored = localStorage.getItem(KEY);
  if (stored === "light" || stored === "dark") document.documentElement.dataset.theme = stored;
  button?.addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem(KEY, next);
    onChange();
  });
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (!localStorage.getItem(KEY)) onChange();
  });
}
