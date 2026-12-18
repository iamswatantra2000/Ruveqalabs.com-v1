"use client";

import { ChevronDown } from "lucide-react";
import { useEffect, useState } from "react";

import { Problem, Spin } from "./flow-ui";
import { stageOf } from "./stage";
import { dayTime, num } from "./ui";
import { dueDay } from "@/features/eightd/report-parts";
import { apiGetClient } from "@/lib/api/client";
import { ApiError, type History as HistoryList, type HistoryItem, type NcrDetail, type NcrStatus } from "@/lib/api/types";

const str = (v: unknown) => (typeof v === "string" ? v : "");
const FIELD: Record<string, string> = {
  title: "title",
  customer: "customer",
  complaint_ref: "complaint reference",
  part_no: "part number",
  line: "line",
  defect_code: "defect",
  description: "description",
  serials: "serials",
  lots: "lots",
  due_on: "8D due date",
};

/** One recorded change as a sentence. An action this build doesn't know still shows. */
function phrase({ action, data: d }: HistoryItem, ncr: NcrDetail): string {
  switch (action) {
    case "ncr.created":
      return "Raised the NCR";
    case "ncr.updated":
      return `Changed the ${(Array.isArray(d.changed) ? d.changed : []).map((k) => FIELD[String(k)] ?? String(k)).join(", ")}`;
    case "ncr.status_changed":
      return d.to === "closed" ? "Closed the NCR" : `Moved it to ${stageOf(str(d.to) as NcrStatus)}`;
    case "ncr.range_confirmed":
      return `Blocked ${num(Number(d.parts ?? 0))} ${d.by_hand || d.units ? "pieces" : "parts"} (${str(d.label)}${str(d.reason) ? `: ${str(d.reason)}` : ""})`;
    case "containment.task_done":
      return `Finished a containment task: ${str(d.title)}`;
    case "ncr.causes_ranked":
      return "Ranked the causes";
    case "ncr.factor_decided":
      return `${d.decision === "confirmed" ? "Confirmed" : d.decision === "dismissed" ? "Dismissed" : "Reopened"} a cause: ${ncr.findings?.factors.find((f) => f.key === d.factor)?.label ?? (str(d.factor).startsWith("change:") ? "a change that was taken back" : str(d.factor))}`;
    case "ncr.cause_added":
      return `Added a cause by hand: ${str(d.label)}`;
    case "ncr.change_added":
      return `Added by hand: ${str(d.label)}`;
    case "ncr.change_withdrawn":
      return "Took back a change";
    case "ncr.causes_confirmed":
      return "Finished finding the cause";
    case "8d.ai_drafted":
      return `Drafted ${str(d.section)} with AI (${str(d.model)})`;
    case "8d.section_saved":
      return `${d.source === "ai" ? "Accepted the AI draft of" : d.source === "ai_edited" ? "Edited the AI draft of" : "Wrote"} ${str(d.section)}`;
    case "ncr.reviewed":
      return d.approved ? "Approved the 8D" : `Returned the 8D: ${str(d.note)}`;
    case "ncr.due_changed":
      return d.to ? `Set the 8D due date to ${dueDay(str(d.to))}${d.from ? ` (was ${dueDay(str(d.from))})` : ""}` : "Cleared the 8D due date";
    case "capa.owner_reminded":
      return `Emailed the owner of a late action: ${str(d.title)}`;
    case "capa.email_changed":
      return `${d.set ? "Set" : "Removed"} the reminder email of an action: ${str(d.title)}`;
    case "ncr.photo_added":
      return `Added a photo to ${str(d.section)}: ${str(d.caption)}`;
    case "ncr.photo_removed":
      return `Removed a photo from ${str(d.section)}: ${str(d.caption)}`;
    case "capa.action_added":
      return `Added an action: ${str(d.title)}`;
    case "capa.action_removed":
      return "Removed an action";
    case "capa.action_done":
      return `Finished an action: ${str(d.title)}`;
    default:
      return action.replace(/[._]/g, " ");
  }
}

/** Who did what on this NCR, newest first (S15). Closed until asked for, at the foot of every
 *  step, so it never competes with the step's own work. */
export function History({ ncr }: { ncr: NcrDetail }) {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState<HistoryItem[] | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  // `ncr` is a new object after each refresh, so an open history follows the work.
  useEffect(() => {
    if (!open) return;
    let live = true;
    apiGetClient<HistoryList>(`/ncrs/${ncr.id}/history`)
      .then((h) => {
        if (!live) return;
        setItems(h.items);
        setProblem(null);
      })
      .catch((err) => live && setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again."));
    return () => {
      live = false;
    };
  }, [open, ncr]);

  return (
    <details
      // Opened before the page's script ran: that toggle was missed.
      ref={(el) => {
        if (el?.open) setOpen(true);
      }}
      className="group print:hidden"
      onToggle={(e) => setOpen(e.currentTarget.open)}
    >
      <summary className="inline-flex min-h-11 cursor-pointer list-none items-center gap-2 type-body-sm font-medium text-fg-secondary hover:text-fg-primary [&::-webkit-details-marker]:hidden">
        History
        <ChevronDown aria-hidden size={15} className="text-fg-muted duration-fast group-open:rotate-180" />
      </summary>
      <div className="mt-3 flex flex-col gap-4">
        <Problem text={problem} />
        {items ? (
          <ol className="qi-card fl-list">
            {items.map((i, n) => (
              <li key={`${i.at}-${n}`} className="grid gap-x-8 gap-y-1 px-7 py-4 sm:grid-cols-[170px_minmax(0,1fr)_auto]">
                <span className="type-body-sm text-fg-muted tnum">{dayTime(i.at, ncr.time_zone)}</span>
                <span className="min-w-0 break-words type-body-sm text-fg-primary">{phrase(i, ncr)}</span>
                <span className="type-body-sm text-fg-secondary">{i.who ?? "System"}</span>
              </li>
            ))}
          </ol>
        ) : (
          !problem && (
            <p role="status" className="flex items-center gap-2 type-body-sm text-fg-muted">
              <Spin /> Loading the history…
            </p>
          )
        )}
      </div>
    </details>
  );
}
