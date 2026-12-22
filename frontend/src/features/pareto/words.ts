import type { ParetoBar, ParetoList, ParetoWhere } from "@/lib/api/types";

/** Defect Pareto words (Figma page "Defect Pareto", approved 22 Dec 2026). */

export { count, PERIODS, weeksFrom } from "@/features/capability/words";

export const NO_CODE = "no-code";
const DIMS = ["line", "station", "part_no"] as const;

export type Place = { weeks: number | null; where: ParetoWhere };

/** The place from the address: one of line, station or part number. */
export function whereFrom(sp: Record<string, string | undefined>): ParetoWhere {
  for (const d of DIMS) {
    const v = sp[d]?.trim();
    if (v) return [d, v.slice(0, 200)];
  }
  return null;
}

export function query({ weeks, where }: Place): string {
  const q = new URLSearchParams();
  if (weeks) q.set("weeks", String(weeks));
  if (where) q.set(where[0], where[1]);
  const s = q.toString();
  return s ? `?${s}` : "";
}

/** "Crack · CRK-01"; a reject without a code is its own row. */
export function defectName(b: Pick<ParetoBar, "code" | "name">): string {
  if (!b.code) return "No defect code";
  return b.name && b.name.toUpperCase() !== b.code ? `${b.name} · ${b.code}` : b.code;
}

export const slug = (b: Pick<ParetoBar, "code">) => encodeURIComponent(b.code ?? NO_CODE);

export const pct = (n: number) => `${Math.round(n)}%`;
export const rate = (n: number | null) => (n === null ? "" : String(Number(n.toFixed(1))));
export const plural = (n: number, one: string, many = `${one}s`) => (n === 1 ? one : many);

/** "W49" from "2026-W49". */
export const wk = (week: string) => week.split("-")[1] ?? week;

/** Weeks between the first and last with nothing checked: a file not loaded, or a shutdown. The
 *  chart has no bar for them, so the page says it: "2 weeks before" must not hide a hole. */
export function missingWeeks(weeks: string[]): string[] {
  const has = new Set(weeks);
  const out: string[] = [];
  const last = weeks.at(-1);
  if (!last) return out;
  for (let w = nextWeek(weeks[0]!); w < last; w = nextWeek(w)) if (!has.has(w)) out.push(w);
  return out;
}

/** The ISO week after "2026-W49". 4 January is always in week 1. */
function nextWeek(week: string): string {
  const [y, n] = week.split("-W").map(Number) as [number, number];
  const jan4 = new Date(Date.UTC(y, 0, 4));
  const thursday = new Date(Date.UTC(y, 0, 4 - ((jan4.getUTCDay() + 6) % 7) + 3 + 7 * n));
  const year = thursday.getUTCFullYear();
  const no = Math.floor((thursday.getTime() - Date.UTC(year, 0, 1)) / 86_400_000 / 7) + 1;
  return `${year}-W${String(no).padStart(2, "0")}`;
}

/** "No inspection results for W48." or "" when every week has some. */
export function gapLine(weeks: string[]): string {
  const m = missingWeeks(weeks).map(wk);
  if (!m.length) return "";
  if (m.length > 3) return `No inspection results for ${m.length} of the weeks in between.`;
  return `No inspection results for ${m.length > 1 ? `${m.slice(0, -1).join(", ")} and ` : ""}${m.at(-1)}.`;
}

/** The line under the title: what is rising, or why nothing can be. */
export function risingLine(d: ParetoList): string | null {
  if (!d.bars.length) return null;
  if (!d.judged) return "Rising shows from the third week of data: each week is compared with the weeks before it.";
  const up = d.bars.filter((b) => b.rising);
  if (!up.length) return null;
  const names = up.map((b) => (b.name ?? b.code ?? "No defect code").toLowerCase());
  return `Rising in ${d.latest_week ? wk(d.latest_week) : "the newest week"}: ${names.join(", ")}.`;
}

export function whereWords(where: ParetoWhere): string {
  if (!where) return "All stations";
  const [d, v] = where;
  return d === "line" ? `Line ${v}` : d === "station" ? `Station ${v}` : `Part ${v}`;
}
