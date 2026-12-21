"use client";

import { useState } from "react";

import { count, value, withUnit } from "./words";
import { Problem, Spin } from "@/features/ncr/flow-ui";
import { apiGetClient } from "@/lib/api/client";
import { ApiError, type DriftDetail, type DriftParts } from "@/lib/api/types";
import { dayTime } from "@/lib/plant-time";

/** The parts made since the drift began, those outside the limits first. */
export function Parts({ w, first }: { w: DriftDetail; first: DriftParts }) {
  const [rows, setRows] = useState(first.rows);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  async function more() {
    setBusy(true);
    setProblem(null);
    try {
      const next = await apiGetClient<DriftParts>(`/drift/${w.id}/parts?limit=50&offset=${rows.length}`);
      setRows((now) => [...now, ...next.rows]);
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }
  const limits = w.low !== null || w.high !== null;
  return (
    <section className="pt-rise pt-rise-3 flex flex-col gap-3">
      <h2 className="fl-h3 tnum text-fg-primary">
        {first.outside ? "Parts to check" : "Parts made since then"}, {count(first.parts)}
      </h2>
      <div className="qi-card">
        <table className="ask-table tnum">
          <thead className="sr-only">
            <tr>
              <th scope="col">Part</th>
              <th scope="col">Made</th>
              <th scope="col">Value</th>
              <th scope="col">Limits</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.serial_no}>
                <th scope="row" className="font-mono">
                  {r.serial_no}
                </th>
                <td>{dayTime(r.ts, w.time_zone)}</td>
                <td className={r.outside ? "font-medium text-danger-fg" : "text-fg-primary"}>{withUnit(w, shown(w, r.value))}</td>
                <td>{!limits ? "" : !r.outside ? "Within the limits" : w.high !== null && r.value > w.high ? "Above the limit" : "Below the limit"}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length < first.parts && (
          <button type="button" onClick={() => void more()} disabled={busy} className="flex min-h-13 w-full items-center gap-2 border-t border-subtle px-8 type-body-sm font-medium text-accent-fg duration-fast hover:bg-sunken">
            <Spin on={busy} /> Show more
          </button>
        )}
      </div>
      <Problem text={problem} />
    </section>
  );
}

/** One part's value, one digit finer than the averages: 53.02 must not read as 53.0, the limit. */
function shown(w: DriftDetail, v: number): string {
  const digits = (value(w, v).split(".")[1]?.length ?? 0) + 1;
  return v.toFixed(digits);
}
