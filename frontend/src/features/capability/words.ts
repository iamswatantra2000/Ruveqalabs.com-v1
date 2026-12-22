import type { Tone } from "@/features/ncr/flow-ui";
import type { CapabilityRow } from "@/lib/api/types";

/** Process capability words (Figma page "Process capability", approved 22 Dec 2026). */

export const GOOD = 1.67;
export const FAIR = 1.33;

export const PERIODS: { label: string; weeks: number | null }[] = [
  { label: "4 weeks", weeks: 4 },
  { label: "13 weeks", weeks: 13 },
  { label: "All", weeks: null },
];

/** 4 or 13 from the address; anything else means all the data. */
export function weeksFrom(raw: string | undefined): number | null {
  const n = Number(raw);
  return PERIODS.some((p) => p.weeks === n) ? n : null;
}

export const query = (weeks: number | null) => (weeks ? `?weeks=${weeks}` : "");

export function periodWords(weeks: number | null): string {
  return weeks ? `Last ${weeks} weeks of plant data` : "All plant data";
}

const N = new Intl.NumberFormat("en-IN");
export const count = (n: number) => N.format(n);
export const two = (n: number) => n.toFixed(2);

/** "press_force" → "Press force". */
export function measurement(parameter: string): string {
  const s = parameter.replace(/_/g, " ").trim();
  return s.charAt(0).toUpperCase() + s.slice(1);
}

/** "ST20 · T-42 · Press force"; the machine shows when the plant named one. */
export function rowName(r: CapabilityRow): string {
  return [r.station, r.equipment_id, r.tool, measurement(r.parameter)].filter(Boolean).join(" · ");
}

const num = (n: number) => String(Number(n.toPrecision(6)));

export function limitsWords(r: CapabilityRow): string {
  const u = r.unit ? ` ${r.unit}` : "";
  const lim =
    r.low !== null && r.high !== null
      ? `Limits ${num(r.low)}–${num(r.high)}${u}`
      : r.high !== null
        ? `Upper limit ${num(r.high)}${u}`
        : r.low !== null
          ? `Lower limit ${num(r.low)}${u}`
          : "No limits";
  return `${lim} · ${count(r.parts)} part${r.parts === 1 ? "" : "s"}`;
}

export function chip(r: CapabilityRow): { tone: Tone; label: string } {
  if (r.why === "too_few") return { tone: "neutral", label: "Too few parts" };
  if (r.why === "no_limits") return { tone: "neutral", label: "No limits" };
  if (r.level === "good") return { tone: "success", label: "Capable" };
  if (r.level === "fair") return { tone: "warning", label: "Below target" };
  return { tone: "danger", label: "Not capable" };
}

/** Under the Cpk: what centring would give, or that it is already centred. */
export function centred(r: CapabilityRow): string {
  if (r.cp === null || r.cpk === null) return r.cpk === null ? "" : "One limit only";
  return r.cp - r.cpk < 0.05 ? "Well centred" : `Centred: ${two(r.cp)}`;
}

/** The row's short sentence for the list: the rule's sentence without its last details. */
export function shortSays(r: CapabilityRow): string {
  if (r.why === "too_few") return `Needs at least 100 parts; ${count(r.parts)} so far.`;
  if (r.why === "no_limits") return "No limits in the plant file.";
  if (r.level === "good") return "Parts sit well inside the limits.";
  const side = r.near ? ` the ${r.near} limit` : " a limit";
  if (r.why === "off_centre")
    return r.level === "poor" ? `Runs off centre, close to${side}.` : `Capable, but runs closer to${side}.`;
  return r.level === "poor" ? "The spread is too wide for the limits." : "Capable, but the spread is close to the limits.";
}

/** Colour of a Cpk value in a chart, the same thresholds as the chip. */
export function solid(cpk: number): string {
  const v = Number(cpk.toFixed(2));
  return v >= GOOD ? "var(--success-solid)" : v >= FAIR ? "var(--warning-solid)" : "var(--danger-solid)";
}
