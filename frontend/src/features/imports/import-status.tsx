import type { ImportStatus } from "@/lib/api/types";

const STYLE: Record<ImportStatus, { label: string; tone: string; dot: string }> = {
  needs_match: { label: "Match columns", tone: "border-warning-border bg-warning-bg text-warning-fg", dot: "bg-warning-solid" },
  needs_answer: { label: "One question", tone: "border-warning-border bg-warning-bg text-warning-fg", dot: "bg-warning-solid" },
  has_errors: { label: "Needs fixes", tone: "border-danger-border bg-danger-bg text-danger-fg", dot: "bg-danger-solid" },
  ready: { label: "Ready to load", tone: "border-info-border bg-info-bg text-info-fg", dot: "bg-info-solid" },
  loaded: { label: "Loaded", tone: "border-success-border bg-success-bg text-success-fg", dot: "bg-success-solid" },
  rolled_back: { label: "Rolled back", tone: "border-default bg-sunken text-fg-secondary", dot: "bg-fg-muted" },
  discarded: { label: "Discarded", tone: "border-default bg-sunken text-fg-secondary", dot: "bg-fg-muted" },
};

export function ImportStatusChip({ status }: { status: ImportStatus }) {
  const s = STYLE[status];
  return (
    <span className={`inline-flex h-6 items-center gap-1.5 rounded-full border px-2 type-caption font-medium whitespace-nowrap ${s.tone}`}>
      <span aria-hidden className={`size-1.5 rounded-full ${s.dot}`} />
      {s.label}
    </span>
  );
}
