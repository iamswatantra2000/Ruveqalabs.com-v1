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
