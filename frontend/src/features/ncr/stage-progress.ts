import { BadgeCheck, Flag, PenLine, Search, ShieldCheck, type LucideIcon } from "lucide-react";

import { num } from "./ui";
import type { NcrDetail, Section } from "@/lib/api/types";

/** The 8D sections a person works through; D5 and D6 are written together as actions. */
export const WRITE_ITEMS = ["D1", "D2", "D3", "D4", "D5", "D7", "D8"];

export function isWritten(ncr: NcrDetail, id: string): boolean {
  if (id === "D5") return ncr.actions.some((a) => a.kind === "corrective") && ncr.actions.every((a) => a.check);
  const section: Section | undefined = ncr.report?.[id as keyof typeof ncr.report];
  return Boolean(section?.text && section.accepted);
}

/** How many of the eight sections are done; "D5" counts for D5 and D6. */
export const writtenCount = (ncr: NcrDetail) => WRITE_ITEMS.filter((id) => isWritten(ncr, id)).reduce((sum, id) => sum + (id === "D5" ? 2 : 1), 0);

const plural = (n: number, one: string, many = `${one}s`) => `${num(n)} ${n === 1 ? one : many}`;

/** What each of the five steps found so far, in STAGES order, from the NCR's own records. */
export function stageProgress(ncr: NcrDetail, current: number): { icon: LucideIcon; note: string; progress: number }[] {
  const factors = ncr.findings?.factors ?? [];
  const confirmed = factors.filter((f) => f.decision === "confirmed").length;
  const decided = factors.filter((f) => f.decision).length;
  const written = writtenCount(ncr);
  const typed = ncr.by_hand;
  const sorted = ncr.tasks.filter((t) => t.status === "done").length;
  const acted = ncr.actions.filter((a) => a.status === "done").length;
  return [
    { icon: ShieldCheck, note: ncr.containment ? (typed ? `${num(ncr.containment.parts)} blocked` : `${plural(ncr.containment.parts, ncr.containment.unit_kind === "lot" ? "piece" : "part")} blocked`) : ncr.status === "draft" ? "Finish the draft first" : typed ? "Nothing blocked yet" : "Block the suspect parts", progress: typed && ncr.tasks.length ? sorted / ncr.tasks.length : 0 },
    {
      icon: Search,
      note: confirmed ? (typed ? `${num(confirmed)} confirmed` : `${plural(confirmed, "cause")} confirmed`) : typed ? "No cause yet" : factors.length ? `${plural(factors.length, "cause")} to check` : "Compare with good parts",
      progress: typed
        ? // Two answers: why it happened, and why it wasn't caught.
          (["occurrence", "escape"] as const).filter((g) => factors.some((f) => f.group === g && f.decision === "confirmed")).length / 2
        : factors.length
          ? decided / factors.length
          : 0,
    },
    { icon: PenLine, note: current > 2 ? "All 8 sections" : `${written} of 8 sections`, progress: written / 8 },
    { icon: BadgeCheck, note: current > 3 ? "Approved" : "Waiting for a decision", progress: 0 },
    { icon: Flag, note: current > 4 ? "NCR closed" : ncr.actions.length ? `${acted} of ${plural(ncr.actions.length, "action")} done` : "Finish the fixes", progress: ncr.actions.length ? acted / ncr.actions.length : 0 },
  ];
}
