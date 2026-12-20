"use client";

import { useState } from "react";

import { ListLink } from "./list-link";
import { type Asked, query } from "./questions";
import { count, label } from "./ui";
import { Problem, Spin } from "@/features/ncr/flow-ui";
import { apiGetClient } from "@/lib/api/client";
import { ApiError, type AskRow, type AskTable } from "@/lib/api/types";
import { day, dayTime } from "@/lib/plant-time";

/** The records behind the answer, each with the row of the plant's file. */
export function Records({ plant, asked, table, timeZone, link = false }: { plant: string; asked: Asked; table: AskTable; timeZone: string; link?: boolean }) {
  const [rows, setRows] = useState<AskRow[]>(table.rows);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const history = asked.question === "history"; // two short tables, always whole
  const five = history && table.columns.length === 5; // the same widths in both, so they line up

  async function more() {
    if (busy) return;
    setBusy(true);
    setProblem(null);
    try {
      const next = await apiGetClient<{ rows: AskRow[] }>(`/ask/answer/records?${query(plant, asked, rows.length)}`);
      setRows((now) => [...now, ...next.rows]);
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }
  function show(row: AskRow, c: AskTable["columns"][number]) {
    const v = row.cells[c.key];
    if (c.kind !== "time") return v;
    if (!v) return "Not recorded";
    return v.length === 10 ? day(v, "UTC") : dayTime(v, timeZone);
  }
  return (
    <section aria-label={table.title} className="pt-rise pt-rise-3 flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className={`${label} tnum`}>
          {table.title}
          {!history && ` · ${rows.length < table.total ? `${count(rows.length)} of ` : ""}${count(table.total)}`}
        </h2>
        {link && table.file && <ListLink plant={plant} asked={asked} />}
      </div>
      <div className="qi-card">
        <table className={`ask-table tnum ${five ? "table-fixed" : ""}`}>
          {five && (
            <colgroup>
              {["w-[16%]", "w-[16%]", "w-[26%]", "w-[16%]", "w-[26%]"].map((w, i) => (
                <col key={i} className={w} />
              ))}
            </colgroup>
          )}
          <thead className={table.columns[0]?.key === "what" ? "sr-only" : undefined}>
            <tr>
              {table.columns.map((c) => (
                <th key={c.key} scope="col">
                  {c.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>
                {table.columns.map((c, n) => {
                  const code = c.kind === "code" ? "font-mono" : undefined;
                  if (n === 0) {
                    return (
                      <th key={c.key} scope="row" className={code}>
                        {show(r, c)}
                      </th>
                    );
                  }
                  return (
                    <td key={c.key} className={r.alert === c.key ? "text-danger-fg" : code}>
                      {show(r, c)}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length < table.total && (
          <button type="button" onClick={() => void more()} disabled={busy} className="flex min-h-13 w-full items-center gap-2 border-t border-subtle px-8 type-body-sm font-medium text-accent-fg duration-fast hover:bg-sunken">
            <Spin on={busy} /> Show more
          </button>
        )}
      </div>
      <Problem text={problem} />
    </section>
  );
}
