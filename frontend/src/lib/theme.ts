/** Signal themes. `floor` is set by the floor route group, never chosen by a person. */
export const THEMES = ["light", "dark"] as const;
export type Theme = (typeof THEMES)[number];
export const THEME_COOKIE = "rq_theme";
/** Light first (UI v2, 12 Dec): a calm gradient wash for long desk sessions; Dark is one click away. */
export const DEFAULT_THEME: Theme = "light";

export function parseTheme(value: string | undefined): Theme {
  return THEMES.find((t) => t === value) ?? DEFAULT_THEME;
}
