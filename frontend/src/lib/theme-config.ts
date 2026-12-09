/**
 * FlowMind has two looks: Paper (light) and Night (dark). Each is a set of CSS variables in
 * app/globals.css, chosen with the `data-theme` attribute on <html>.
 *
 * The choice is saved in localStorage. A tiny script in app/layout.tsx applies it before the
 * page is painted, so there is no flash of the wrong colours.
 *
 * This file has no React code, so the server layout can import it too.
 * The React hook lives in lib/theme.ts.
 */

export const THEMES = [
  { id: "paper", label: "Paper" },
  { id: "night", label: "Night" },
] as const;

export type ThemeId = (typeof THEMES)[number]["id"];

export const DEFAULT_THEME: ThemeId = "paper";
export const THEME_STORAGE_KEY = "flowmind_theme";

/** Runs in <head> before the first paint (see app/layout.tsx). */
export const THEME_INIT_SCRIPT = `(function(){try{var t=localStorage.getItem("${THEME_STORAGE_KEY}");if(t==="paper"||t==="night")document.documentElement.setAttribute("data-theme",t)}catch(e){}})()`;
