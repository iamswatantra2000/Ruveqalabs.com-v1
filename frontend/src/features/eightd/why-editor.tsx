"use client";

import { Plus } from "lucide-react";

import { WHY_PARTS } from "./why-list";
import { btn } from "@/features/ncr/flow-ui";
import type { Why } from "@/lib/api/types";

type Row = { key: number; why: string; because: string };
export type WhyRows = Record<Why["part"], Row[]>;

const MOST = 7;
let next = 0;
const row = (why = "", because = ""): Row => ({ key: next++, why, because });

/** The saved 5-Why as editable rows, with one empty row to start from. */
export function emptyWhys(saved: Why[] = []): WhyRows {
  const of = (part: Why["part"]) => {
    const rows = saved.filter((w) => w.part === part).map((w) => row(w.why, w.because));
    return rows.length ? rows : [row()];
  };
  return { occurrence: of("occurrence"), escape: of("escape") };
}

const blank = (r: Row) => !r.why.trim() && !r.because.trim();

/** What to save: rows with something in them, in order. */
export const filledWhys = (rows: WhyRows) =>
  WHY_PARTS.flatMap(([part]) => rows[part].filter((r) => !blank(r)).map((r) => ({ part, why: r.why, because: r.because })));

/** True while a row has a question and no answer, or the other way round. */
export const unfinished = (rows: WhyRows) => filledWhys(rows).some((r) => r.why.trim().length < 3 || r.because.trim().length < 2);

/** Two lists of "why, because". Each next why asks about the answer above it. */
export function WhyEditor({ rows, onChange }: { rows: WhyRows; onChange: (rows: WhyRows) => void }) {
  return (
    <div className="flex flex-col gap-7 pt-4">
      {WHY_PARTS.map(([part, head]) => {
        const list = rows[part];
        const set = (to: Row[]) => onChange({ ...rows, [part]: to });
        return (
          <fieldset key={part} className="flex flex-col gap-4">
            <legend className="mb-3 type-body font-semibold text-fg-primary">5-Why: {head.toLowerCase()}</legend>
            {list.map((r, i) => {
              const above = i > 0 ? (list[i - 1]?.because.trim() ?? "") : "";
              const put = (to: Partial<Row>) => set(list.map((x) => (x.key === r.key ? { ...x, ...to } : x)));
              return (
                <div key={r.key} className="grid items-start gap-3 sm:grid-cols-[minmax(0,2fr)_minmax(0,3fr)_auto]">
                  <input
                    aria-label={`Why ${i + 1}, ${head.toLowerCase()}`}
                    value={r.why}
                    onChange={(e) => put({ why: e.target.value })}
                    placeholder={above ? "Why was that?" : part === "occurrence" ? "Why did it happen?" : "Why wasn't it caught?"}
                    maxLength={300}
                    className="pt-field type-body"
                  />
                  <input
                    aria-label={`Because ${i + 1}, ${head.toLowerCase()}`}
                    value={r.because}
                    onChange={(e) => put({ because: e.target.value })}
                    placeholder="Because…"
                    maxLength={600}
                    className="pt-field type-body"
                  />
                  <button type="button" aria-label={`Remove why ${i + 1}, ${head.toLowerCase()}`} className={btn.ghostSm} disabled={list.length === 1 && blank(r)} onClick={() => set(list.length > 1 ? list.filter((x) => x.key !== r.key) : [row()])}>
                    Remove
                  </button>
                </div>
              );
            })}
            {list.length < MOST && (
              <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => set([...list, row()])}>
                <Plus aria-hidden size={15} strokeWidth={2} /> Add a why
              </button>
            )}
          </fieldset>
        );
      })}
    </div>
  );
}
