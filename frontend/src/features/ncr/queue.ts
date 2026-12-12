/** Work-queue rules shared by Home and the NCR list. Only real API fields: no invented due dates
 *  or owners (they join with their slices). */
import { defectName } from "./ui";
import type { Ncr } from "@/lib/api/types";

/** Lower is more urgent: an uncontained NCR first, then drafts, then contained ones. */
const URGENCY: Record<string, number> = { investigating: 0, draft: 1, contained: 2, in_review: 3, approved: 4, closed: 9 };

export type Urgency = "danger" | "warning" | "none";

export function urgencyOf(n: Ncr): Urgency {
  if (n.status === "investigating") return "danger"; // suspect parts may still be moving
  if (n.status === "draft") return "warning";
  return "none";
}

/** NCRs whose next move is the quality engineer's. */
export function needsMe(n: Ncr): boolean {
  return n.status === "draft" || n.status === "investigating" || n.status === "contained" || n.status === "approved";
}

export function byUrgency(a: Ncr, b: Ncr): number {
  return (URGENCY[a.status] ?? 5) - (URGENCY[b.status] ?? 5) || b.created_at.localeCompare(a.created_at);
}

/** The one next step, phrased as a verb. */
export function nextAction(n: Ncr): string {
  switch (n.status) {
    case "draft":
      return "Finish the draft";
    case "investigating":
      return "Confirm containment";
    case "contained":
      return "Close out containment";
    case "in_review":
      return "With the approver";
    case "approved":
      return "Act and close";
    case "closed":
      return "Closed";
    default:
      return "Open";
  }
}

/** "CC-2026-118 · Tata Motors · Line 3 · Crack". */
export function metaLine(n: Ncr): string {
  return [n.complaint_ref, n.customer, n.part_no, n.line, n.defect_code && defectName(n.defect_code)].filter(Boolean).join(" · ");
}

/** NCR list tabs (Figma 22:1188). */
export const TABS = [
  { id: "me", label: "Needs me" },
  { id: "open", label: "Open" },
  { id: "waiting", label: "Waiting on others" },
  { id: "closed", label: "Closed" },
  { id: "all", label: "All" },
] as const;
export type TabId = (typeof TABS)[number]["id"];

export const TAB_FILTER: Record<TabId, (n: Ncr) => boolean> = {
  me: needsMe,
  open: (n) => n.status !== "closed",
  waiting: (n) => n.status === "in_review",
  closed: (n) => n.status === "closed",
  all: () => true,
};

const MIN = 60_000;
/** "just now", "12 min ago", "3 h ago", "2 days ago". */
export function ago(iso: string, now = Date.now()): string {
  const m = Math.max(0, Math.round((now - new Date(iso).getTime()) / MIN));
  if (m < 1) return "just now";
  if (m < 60) return `${m} min ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h} h ago`;
  const d = Math.round(h / 24);
  return d === 1 ? "1 day ago" : `${d} days ago`;
}
