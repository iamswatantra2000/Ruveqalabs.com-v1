import { CircleCheck, CircleDashed, Circle, Clock, Contrast, type LucideIcon } from "lucide-react";

/** Docs/Status pill (Figma 68:235). Always icon + word; Planned / Coming soon / Draft are neutral,
 *  In progress uses accent-subtle, Done success tokens. */
export type DocsStatus = "planned" | "coming-soon" | "draft" | "in-progress" | "done" | "not-started";

const PILL: Record<DocsStatus, { label: string; icon: LucideIcon; box: string; text: string }> = {
  planned: { label: "Planned", icon: CircleDashed, box: "bg-raised border-default", text: "text-fg-secondary" },
  "coming-soon": { label: "Coming soon", icon: Clock, box: "bg-raised border-default", text: "text-fg-secondary" },
  draft: { label: "Draft", icon: Contrast, box: "bg-raised border-default", text: "text-fg-secondary" },
  "in-progress": { label: "In progress", icon: Contrast, box: "bg-accent-subtle border-accent-subtle", text: "text-accent-fg" },
  done: { label: "Done", icon: CircleCheck, box: "bg-success-bg border-success-border", text: "text-success-fg" },
  "not-started": { label: "Not started", icon: Circle, box: "bg-canvas border-default", text: "text-fg-muted" },
};

export function StatusPill({ status, className = "" }: { status: DocsStatus; className?: string }) {
  const p = PILL[status];
  const Icon = p.icon;
  return (
    <span
      className={`inline-flex shrink-0 items-center gap-1 rounded-full border px-2 py-0.5 type-docs-caption ${p.box} ${p.text} ${className}`}
    >
      <Icon aria-hidden size={12} strokeWidth={1.5} />
      {p.label}
    </span>
  );
}
