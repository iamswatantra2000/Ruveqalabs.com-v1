import { Clock, Target } from "lucide-react";
import type { ReactNode } from "react";

import { formatDate } from "./format-date";
import { StatusPill } from "./status-pill";
import { TypePill } from "./type-pill";

/** Docs/Page header (Figma 69:1499; floor 92:6179–92:6271). 720 wide, with a hairline under it.
 *  Eyebrow: type pill, plus the position or a count. Then the H1, the description (Lead) and, for
 *  lessons, the Goal box. Last, the meta line (time, updated). Floor density: Floor/H1, the Lead
 *  in medium weight, a larger Goal box (20 px icon, Floor/Body) and meta in Docs/Body. Breadcrumbs
 *  sit above it as their own component. No hooks, so it works from server and client. */
export function PageHeader({
  type,
  eyebrow,
  title,
  lead,
  goal,
  time,
  updated,
  completed,
  pill,
}: {
  type: string;
  eyebrow?: string;
  title: string;
  lead?: string;
  goal?: string;
  time?: string;
  updated?: string;
  completed?: boolean;
  /** Replaces the type pill (D10 uses the Planned status pill). */
  pill?: ReactNode;
}) {
  return (
    <header className="flex max-w-docs-content flex-col items-start gap-4 border-b border-subtle pb-8">
      <div className="flex flex-wrap items-center gap-2">
        {pill ?? <TypePill type={type} />}
        {eyebrow ? <span className="type-docs-caption text-fg-muted [[data-density=floor]_&]:type-docs-small">{eyebrow}</span> : null}
        {completed ? <StatusPill status="done" /> : null}
      </div>
      <h1 className="!m-0 type-docs-h1 text-fg-primary [[data-density=floor]_&]:type-docs-floor-h1">{title}</h1>
      {lead ? <p className="!m-0 type-docs-lead text-fg-secondary [[data-density=floor]_&]:font-medium">{lead}</p> : null}
      {goal ? (
        <p className="!m-0 flex w-full gap-3 rounded-button border border-subtle bg-surface px-4 py-3 type-docs-small text-fg-secondary [[data-density=floor]_&]:px-5 [[data-density=floor]_&]:py-4 [[data-density=floor]_&]:type-docs-floor-body">
          <Target aria-hidden strokeWidth={1.5} className="mt-[3px] size-4 shrink-0 text-accent-fg [[data-density=floor]_&]:mt-1 [[data-density=floor]_&]:size-5" />
          <span>
            <strong className="font-semibold text-fg-primary">Goal:</strong> {goal}
          </span>
        </p>
      ) : null}
      {time || updated ? (
        <p className="!m-0 flex flex-wrap items-center gap-4 type-docs-caption text-fg-muted [[data-density=floor]_&]:type-docs-body">
          {time ? (
            <span className="flex items-center gap-2">
              <Clock aria-hidden size={14} strokeWidth={1.5} />
              {time}
            </span>
          ) : null}
          {updated ? (
            <span>
              Updated <time dateTime={updated}>{formatDate(updated)}</time>
            </span>
          ) : null}
        </p>
      ) : null}
    </header>
  );
}
