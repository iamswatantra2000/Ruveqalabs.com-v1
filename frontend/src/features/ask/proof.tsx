"use client";

import { useEffect, useEffectEvent, useState } from "react";

import { type Asked, query } from "./questions";
import { Problem, Spin } from "@/features/ncr/flow-ui";
import { apiGetClient } from "@/lib/api/client";
import type { AskRow, AskTable } from "@/lib/api/types";
import { day, dayTime } from "@/lib/plant-time";

const PAGE = 20;

type Props = {
  plant: string;
  asked: Asked;
  table: AskTable;
  timeZone: string;
  /** Only the parts in this place; they are loaded when it opens. */
  place?: string;
  /** Opens one part. Left out when the rows are not parts. */
  onPart?: (number: string) => void;
};

/** The records behind an answer, for the narrow panel: one line per record, then the file and row
 *  it comes from. */
export function Proof({ plant, asked, table, timeZone, place, onPart }: Props) {
  const part = place !== undefined;
  const [rows, setRows] = useState<AskRow[]>(part ? [] : table.rows);
  const [left, setLeft] = useState(part || table.rows.length < table.total);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  async function more() {
    if (busy) return;
    setBusy(true);
    setProblem(null);
    const q = query(plant, asked, rows.length);
    q.set("limit", String(PAGE));
    if (place !== undefined) q.set("place", place);
    try {
      const next = await apiGetClient<{ rows: AskRow[] }>(`/ask/answer/records?${q}`);
      const all = [...rows, ...next.rows];
      setRows(all);
      setLeft(next.rows.length === PAGE && (part || all.length < table.total));
    } catch {
      setProblem("The records didn’t load. Try again.");
    } finally {
      setBusy(false);
    }
  }
  const arrive = useEffectEvent(() => {
    if (part && !rows.length) void more();
  });
  useEffect(() => {
    const soon = setTimeout(() => arrive());
    return () => clearTimeout(soon);
  }, []);

  const said = (r: AskRow, c: AskTable["columns"][number]) => {
    const v = r.cells[c.key];
    if (!v || c.kind !== "time") return v;
    return v.length === 10 ? day(v, "UTC") : dayTime(v, timeZone);
  };
  const [first, ...others] = table.columns;
  const rest = others.filter((c) => c.key !== "source" && !(part && c.key === "where"));
  return (
    <div className="border-t border-subtle">
      <ul aria-label={table.title}>
        {rows.map((r, i) => {
          const name = first && said(r, first);
          const open = onPart && first?.key === "number" && name;
          const text = (
            <>
              <span className={`block type-body-sm font-medium break-words text-fg-primary ${first?.kind === "code" ? "font-mono text-[13px]" : ""}`}>{name}</span>
              <span className="block type-caption text-fg-secondary tnum">
                {rest
                  .map((c) => [c, said(r, c)] as const)
                  .filter(([, v]) => v)
                  .map(([c, v], n) => (
                    <span key={c.key} className={r.alert === c.key ? "text-danger-fg" : undefined}>
                      {n > 0 && " · "}
                      {v}
                    </span>
                  ))}
              </span>
              <span className="block type-caption break-words text-fg-muted">{r.cells.source}</span>
            </>
          );
          return (
            <li key={i} className="border-t border-subtle first:border-t-0">
              {open ? (
                <button type="button" onClick={() => onPart(name)} className="agent-row w-full px-5 py-2.5">
                  {text}
                </button>
              ) : (
                <div className="px-5 py-2.5">{text}</div>
              )}
            </li>
          );
        })}
      </ul>
      {left && (
        <button type="button" onClick={() => void more()} className="agent-row flex min-h-12 w-full items-center gap-2 border-t border-subtle px-5 type-body-sm font-medium text-accent-fg">
          <Spin on={busy} /> {busy ? "Loading" : "Show more"}
        </button>
      )}
      <Problem text={problem} />
    </div>
  );
}
