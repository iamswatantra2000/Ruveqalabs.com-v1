import { Check, Eye } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";

import { STAGES } from "@/features/ncr/stage";

/** Shared pieces of the Find cause / Write 8D design previews (Figma 25:1637, 26:1741). */

export function PreviewBanner() {
  return (
    <p className="flex items-center gap-2 self-start rounded-full border border-info-border bg-info-bg px-3 py-1 type-caption text-info-fg">
      <Eye aria-hidden size={14} strokeWidth={1.75} />
      Design preview · sample data. This step joins the product with its slice.
    </p>
  );
}

export function PreviewHeader({ actions }: { actions?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-6">
      <div className="flex flex-col gap-2">
        <nav aria-label="Breadcrumb" className="type-body-sm text-fg-muted">
          <Link href="/ncrs" className="hover:text-fg-primary hover:underline">
            NCRs
          </Link>{" "}
          / <span className="font-mono">NCR-014</span>
        </nav>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="font-display text-[26px] leading-9 font-semibold tracking-[-0.02em] text-fg-primary">Cracked BRK-220 brackets · Line 3</h1>
          <span className="rounded-full border border-warning-border bg-warning-bg px-2.5 py-0.5 type-caption text-warning-fg">8D due in 2 days</span>
        </div>
        <p className="type-body-sm text-fg-secondary">Customer complaint CC-2026-118 · OEM-A · 14 returned · CRK-01 Crack</p>
      </div>
      {actions}
    </div>
  );
}

const SUB: Record<string, string> = {
  Contain: "Stock blocked",
  "Find cause": "Confirm the causes",
  "Write 8D": "D4 and D5 to review",
  Approve: "Quality head",
  "Act and close": "Actions and checks",
};

/** Stage nav v2 (Figma 21:1272). */
export function StageNav({ current }: { current: number }) {
  return (
    <ol aria-label="Stages" className="grid grid-cols-5 gap-3">
      {STAGES.map((label, i) => {
        const done = i < current;
        const active = i === current;
        return (
          <li key={label} aria-current={active ? "step" : undefined} className="flex flex-col gap-2.5">
            <span aria-hidden className={`h-[3px] rounded-full ${done ? "bg-success-solid" : active ? "bg-accent-bg" : "bg-strong"}`} />
            <span className="flex items-center gap-2">
              <span
                className={`flex size-5 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold ${
                  done ? "bg-success-bg text-success-fg" : active ? "bg-accent-bg text-fg-on-accent" : "border border-default text-fg-muted"
                }`}
              >
                {done ? <Check aria-hidden size={12} strokeWidth={3} /> : i + 1}
              </span>
              <span className="flex min-w-0 flex-col">
                <span className={`truncate type-body-sm ${active ? "font-semibold text-fg-primary" : done ? "text-fg-secondary" : "text-fg-muted"}`}>{label}</span>
                <span className="truncate type-caption text-fg-muted">{done ? "Done" : SUB[label]}</span>
              </span>
            </span>
          </li>
        );
      })}
    </ol>
  );
}

/** A citation chip: every copilot claim points at its source rows. */
export function Cite({ children }: { children: ReactNode }) {
  return (
    <span className="mx-0.5 inline-flex items-center rounded-[5px] border border-ai-border bg-ai-bg px-1.5 align-[1px] font-mono text-[11px] leading-4 text-ai-fg">{children}</span>
  );
}

/** Sticky action bar at the foot of a step. */
export function ActionBar({ children }: { children: ReactNode }) {
  return (
    <div className="sticky bottom-4 z-[5] flex flex-wrap items-center gap-3 rounded-[12px] border border-default bg-surface px-5 py-3 shadow-overlay">{children}</div>
  );
}
