/** Signal themes. `floor` is set by the floor route group, never chosen by a person. */
export const THEMES = ["dark", "light"] as const;
export type Theme = (typeof THEMES)[number];
export const THEME_COOKIE = "rq_theme";
export const DEFAULT_THEME: Theme = "dark";

export function parseTheme(value: string | undefined): Theme {
  return THEMES.find((t) => t === value) ?? DEFAULT_THEME;
}
