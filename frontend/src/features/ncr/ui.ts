/** Shared class strings for the NCR screens (Signal tokens only). */

export const field =
  "rounded-input border border-default bg-sunken px-3 type-body text-fg-primary outline-none duration-fast placeholder:text-fg-muted hover:border-strong focus:border-accent-fg focus:bg-surface focus:shadow-focus disabled:opacity-60 aria-invalid:border-danger-solid";

const btn = "flex h-control-md items-center justify-center gap-2 rounded-button px-[14px] type-body font-semibold whitespace-nowrap duration-fast disabled:opacity-45";
export const primary = `${btn} bg-accent-bg text-fg-on-accent hover:bg-accent-hover`;
export const secondary = `${btn} border border-default bg-surface text-fg-primary hover:bg-sunken`;
export const ghost = `${btn} text-fg-primary hover:bg-sunken`;

export const TZ = "Asia/Kolkata"; // plant time; plant settings carry their own zone later

const DAY_TIME = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: TZ });
const DAY = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: TZ });
const TIME = new Intl.DateTimeFormat("en-IN", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: TZ });

export const dayTime = (iso: string) => DAY_TIME.format(new Date(iso));
export const day = (iso: string) => DAY.format(new Date(iso));
export const time = (iso: string) => TIME.format(new Date(iso));
export const num = (n: number) => n.toLocaleString("en-IN");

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
