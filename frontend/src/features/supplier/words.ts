import type { SupplierRow } from "@/lib/api/types";

/** Supplier quality words (Figma page "Supplier quality", approved 21 Dec 2026). */

export const PERIODS: { label: string; days: number | null }[] = [
  { label: "30 days", days: 30 },
  { label: "90 days", days: 90 },
  { label: "1 year", days: 365 },
  { label: "All", days: null },
];

const N = new Intl.NumberFormat("en-IN");
export const count = (n: number) => N.format(n);

/** 30, 90 or 365 from the address; anything else means all the data. */
export function daysFrom(raw: string | undefined): number | null {
  const n = Number(raw);
  return PERIODS.some((p) => p.days === n) ? n : null;
}

export const query = (days: number | null) => (days ? `?days=${days}` : "");

export function periodWords(days: number | null): string {
  return days ? `Last ${days === 365 ? "year" : `${days} days`}` : "All plant data";
}

export function ppmWords(r: SupplierRow): string {
  return r.ppm === null ? "No material used" : `${count(Math.round(r.ppm))} PPM`;
}

export function partsWords(r: SupplierRow, days: number | null): string {
  if (r.ppm === null) return `Nothing built with it ${days ? `in ${days === 365 ? "a year" : `${days} days`}` : "in the data"}`;
  return `${count(r.parts_reported)} of ${count(r.parts_built)} parts`;
}

export function ncrWords(r: SupplierRow): [string, string] {
  const close = r.median_days_to_close === null ? null : Math.round(r.median_days_to_close);
  if (!r.ncrs_open && !r.ncrs_closed) return ["No NCRs", "Nothing marked"];
  const open = r.ncrs_open ? `${r.ncrs_open} NCR${r.ncrs_open === 1 ? "" : "s"} open` : `${r.ncrs_closed} NCR${r.ncrs_closed === 1 ? "" : "s"} closed`;
  const rest = !r.ncrs_closed
    ? "None closed yet"
    : r.ncrs_open
      ? `${r.ncrs_closed} closed${close !== null ? `, ${close} day${close === 1 ? "" : "s"} to close` : ""}`
      : close !== null
        ? `${close} day${close === 1 ? "" : "s"} to close`
        : "Closed";
  return [open, rest];
}

export function lotsWords(r: SupplierRow, days: number | null): string {
  if (!r.lots) return days ? `No lots in ${days === 365 ? "a year" : `${days} days`}` : "No lots in the data";
  return `${count(r.lots)} lot${r.lots === 1 ? "" : "s"}`;
}

/** The lots a person confirmed as a cause on the 8D (factor keys are "lot:<type>:<lot>"). */
export function confirmedLots(factors: { kind: string; key: string; decision: string | null }[]): string[] {
  return factors
    .filter((f) => f.kind === "lot" && f.decision === "confirmed")
    .map((f) => decodeURIComponent(f.key.split(":").slice(2).join(":")));
}
