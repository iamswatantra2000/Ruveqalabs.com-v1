"use client";

import { createContext, useContext, useState, type ReactNode } from "react";

import { btn, Problem, Spin } from "./flow-ui";
import { dueDay } from "@/features/eightd/report-parts";
import { useAct } from "@/features/eightd/use-act";
import { apiPut } from "@/lib/api/client";
import type { NcrDetail } from "@/lib/api/types";

const Access = createContext(false);

/** Whether this person may move the customer's date; the API checks again. */
export function DueAccess({ canSet, children }: { canSet: boolean; children: ReactNode }) {
  return <Access value={canSet}>{children}</Access>;
}

/** When the customer wants the 8D, on every step until it is approved: customers move this date. */
export function DueDate({ ncr }: { ncr: NcrDetail }) {
  const canSet = useContext(Access) && ncr.status !== "approved" && ncr.status !== "closed";
  const { busy, problem, run } = useAct();
  const [draft, setDraft] = useState<string | null>(null);
  if (!ncr.due_on && !canSet) return null;
  if (draft === null)
    return (
      <div className="-mt-6 flex min-h-11 items-center gap-3 type-body-sm print:hidden">
        {ncr.due_on && (
          <span className={ncr.late ? "font-medium text-danger-fg" : "text-fg-secondary"}>
            8D due {dueDay(ncr.due_on)}
            {ncr.late ? ", late" : ""}
          </span>
        )}
        {canSet && (
          <button type="button" className="min-h-11 font-medium text-accent-fg hover:underline" onClick={() => setDraft(ncr.due_on ?? "")}>
            {ncr.due_on ? "Change" : "Set the 8D due date"}
          </button>
        )}
      </div>
    );
  return (
    <form
      className="-mt-6 flex flex-col gap-3 print:hidden"
      onSubmit={(e) => {
        e.preventDefault();
        void run("due", () => apiPut(`/ncrs/${ncr.id}/due`, { due_on: draft || null })).then((ok) => ok && setDraft(null));
      }}
    >
      <div className="flex flex-wrap items-end gap-3">
        <label className="flex flex-col gap-2 type-caption text-fg-secondary">
          When does the customer want the 8D?
          <input autoFocus type="date" value={draft} onChange={(e) => setDraft(e.target.value)} className="pt-field type-body" />
        </label>
        <button type="submit" className={btn.primarySm} disabled={!!busy}>
          <Spin on={busy === "due"} /> Save
        </button>
        <button type="button" className={btn.ghostSm} onClick={() => setDraft(null)}>
          Cancel
        </button>
      </div>
      <Problem text={problem} />
    </form>
  );
}
