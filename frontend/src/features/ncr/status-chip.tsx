import type { NcrStatus } from "@/lib/api/types";

const STYLE: Record<string, { label: string; tone: string; dot: string }> = {
  draft: { label: "Draft", tone: "border-default bg-sunken text-fg-secondary", dot: "bg-fg-muted" },
  investigating: { label: "Investigating", tone: "border-warning-border bg-warning-bg text-warning-fg", dot: "bg-warning-solid" },
  contained: { label: "Contained", tone: "border-info-border bg-info-bg text-info-fg", dot: "bg-info-solid" },
  drafting: { label: "Writing 8D", tone: "border-ai-border bg-ai-bg text-ai-fg", dot: "bg-ai-solid" },
  in_review: { label: "In review", tone: "border-info-border bg-info-bg text-info-fg", dot: "bg-info-solid" },
  approved: { label: "Approved", tone: "border-success-border bg-success-bg text-success-fg", dot: "bg-success-solid" },
  closed: { label: "Closed", tone: "border-success-border bg-success-bg text-success-fg", dot: "bg-success-solid" },
};

/** NCR status as a chip: colour plus a text label (never colour alone). */
export function StatusChip({ status }: { status: NcrStatus }) {
  const s = STYLE[status] ?? { label: status.replace(/_/g, " "), tone: "border-default bg-sunken text-fg-secondary", dot: "bg-fg-muted" };
  return (
    <span className={`inline-flex h-6 items-center gap-1.5 rounded-full border px-2 type-caption font-medium whitespace-nowrap ${s.tone}`}>
      <span aria-hidden className={`size-1.5 rounded-full ${s.dot}`} />
      {s.label}
    </span>
  );
}
