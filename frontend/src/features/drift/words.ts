import type { DriftWarning } from "@/lib/api/types";

/** The same sentences as the email (backend drift/service.py). */
export const count = (n: number) => n.toLocaleString("en-US");

/** "press_force" at ST20 -> "Press force at ST20" */
export function nameOf(w: Pick<DriftWarning, "parameter" | "station">): string {
  const words = w.parameter.replaceAll("_", " ").split(/\s+/).filter(Boolean).join(" ");
  return `${words.charAt(0).toUpperCase()}${words.slice(1)} at ${w.station}`;
}

const way = (w: DriftWarning) => (w.now > w.normal ? "up" : "down");

export const says = (w: DriftWarning) => `${nameOf(w)} ${w.kind === "jump" ? "jumped" : "is creeping"} ${way(w)}`;

export const short = (w: DriftWarning, since: string) => (w.kind === "jump" ? `Jumped ${way(w)} on ${since}` : `Creeping ${way(w)} since ${since}`);

/** As many decimals as it takes to see how far it has moved. */
export function value(w: DriftWarning, v: number): string {
  const moved = Math.abs(w.now - w.normal) || 1;
  return v.toFixed(Math.min(6, Math.max(0, 1 - Math.floor(Math.log10(moved)))));
}

export const withUnit = (w: DriftWarning, v: string) => (w.unit ? `${v} ${w.unit}` : v);

export function partsLine(w: DriftWarning): string {
  if (w.low === null && w.high === null) return `${count(w.parts)} parts were made since then. This measurement has no limits set.`;
  if (w.outside === 0) return `All ${count(w.parts)} parts made since then are within the limits.`;
  return `${count(w.outside)} of the ${count(w.parts)} parts made since then ${w.outside === 1 ? "is" : "are"} outside the limits.`;
}

const KINDS: Record<string, string> = {
  tool: "Tool change",
  material: "New material",
  person: "Different person",
  method: "New method",
  setting: "Setting changed",
  measurement: "Measuring changed",
};
export const changeName = (kind: string) => KINDS[kind] ?? "Other change";

/** "one minute before", "3 hours after" */
export function apart(at: string, start: string): string {
  const minutes = Math.round((Date.parse(start) - Date.parse(at)) / 60_000);
  const n = Math.abs(minutes);
  if (n === 0) return "at the same time";
  const [much, unit] = n < 60 ? [n, "minute"] : [Math.round(n / 60), "hour"];
  return `${much === 1 ? (unit === "hour" ? "an" : "one") : much} ${unit}${much === 1 ? "" : "s"} ${minutes > 0 ? "before" : "after"}`;
}
