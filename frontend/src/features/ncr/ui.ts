/** Shared class strings for the NCR screens (Signal tokens only). */

import { buttonClass } from "@/components/ui/button";

export const field =
  "rounded-input border border-default bg-sunken px-3 type-body text-fg-primary outline-none duration-fast placeholder:text-fg-muted hover:border-strong focus:border-accent-fg focus:bg-surface focus:shadow-focus disabled:opacity-60 aria-invalid:border-danger-solid";

// Button v2 "Ink" (Figma 28:1873); styles live in styles/app.css.
export const primary = buttonClass("primary");
export const secondary = buttonClass("secondary");
export const ghost = buttonClass("ghost");
export const ai = buttonClass("ai");

export const TZ = "Asia/Kolkata"; // plant time; plant settings carry their own zone later

const DAY_TIME = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: TZ });
const DAY = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: TZ });
const TIME = new Intl.DateTimeFormat("en-IN", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: TZ });

export const dayTime = (iso: string) => DAY_TIME.format(new Date(iso));
export const day = (iso: string) => DAY.format(new Date(iso));
export const time = (iso: string) => TIME.format(new Date(iso));
const DATE_TIME = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: TZ });
export const dateTime = (iso: string) => DATE_TIME.format(new Date(iso));
export const num = (n: number) => n.toLocaleString("en-IN");

const LOCAL = new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });

/** An ISO time as a datetime-local value in plant time. */
export function toLocal(iso: string | null): string {
  if (!iso) return "";
  const p = Object.fromEntries(LOCAL.formatToParts(new Date(iso)).map((x) => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`;
}
/** Back to an exact time. The end covers its whole minute, so a part made in it is inside. */
export const fromLocal = (v: string, end: boolean) => `${v}:${end ? "59.999" : "00"}+05:30`;

/** "20–21 Nov" or "20 Nov". */
export function dayRange(from: string, to: string): string {
  const a = day(from);
  const b = day(to);
  if (a === b) return a;
  const [da, ma] = a.split(" ");
  const [db, mb] = b.split(" ");
  return ma === mb ? `${da}–${db} ${mb}` : `${a} – ${b}`;
}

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
