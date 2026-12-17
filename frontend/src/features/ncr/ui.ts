/** Shared class strings for the NCR screens (Signal tokens only). */

import { buttonClass } from "@/components/ui/button";

export const field =
  "rounded-input border border-default bg-sunken px-3 type-body text-fg-primary outline-none duration-fast placeholder:text-fg-muted hover:border-strong focus:border-accent-fg focus:bg-surface focus:shadow-focus disabled:opacity-60 aria-invalid:border-danger-solid";

// Button v2 "Ink" (Figma 28:1873); styles live in styles/app.css.
export const primary = buttonClass("primary");
export const secondary = buttonClass("secondary");
export const ghost = buttonClass("ghost");
export const ai = buttonClass("ai");

export { dateTime, day, dayRange, dayTime, fromLocal, time, toLocal, today } from "@/lib/plant-time";
export const num = (n: number) => n.toLocaleString("en-IN");

/** Defect codes of the built-in template "Line 3 export v2"; per-plant master data replaces this. */
export const DEFECTS = [
  { code: "CRK-01", name: "Crack", adjective: "Cracked" },
  { code: "SCR-02", name: "Scratch", adjective: "Scratched" },
  { code: "DIM-03", name: "Dimension out of tolerance", adjective: "Out-of-tolerance" },
  { code: "BUR-04", name: "Burr", adjective: "Burred" },
] as const;

export function defectName(code: string | null): string | null {
  return DEFECTS.find((d) => d.code === code)?.name ?? code;
}

/** Split pasted serials on commas, semicolons, tabs and line breaks. */
export function splitSerials(text: string): string[] {
  return [...new Set(text.split(/[\s,;]+/).map((s) => s.trim().toUpperCase()).filter(Boolean))];
}
