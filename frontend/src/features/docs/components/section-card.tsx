import Link from "next/link";
import type { ReactNode } from "react";

import { ProgressBar } from "./progress-bar";
import { StatusPill, type DocsStatus } from "./status-pill";

/** Docs/Section card (Figma 76:720). Same props as the shell's interim copy. */
export function SectionCard({
  eyebrow,
  status,
  title,
  blurb,
  meta,
  progress,
  href,
  muted,
}: {
  eyebrow: string;
  status?: DocsStatus;
  title: string;
  blurb: string;
  meta?: ReactNode;
  progress?: number;
  href?: string;
  muted?: boolean;
}) {
  const quiet = muted ?? (status === "coming-soon" || status === "planned");
  const body = (
    <>
      <span className="flex w-full items-center justify-between gap-2">
        <span className="type-label text-fg-muted">{eyebrow}</span>
        {status ? <StatusPill status={status} /> : null}
      </span>
      <span className={`type-docs-h4 ${quiet ? "text-fg-secondary" : "text-fg-primary"}`}>{title}</span>
      <span className="type-docs-small text-fg-secondary">{blurb}</span>
      {meta ? <span className="flex flex-wrap items-center gap-x-3 gap-y-1 type-docs-caption text-fg-muted [&>*]:whitespace-nowrap">{meta}</span> : null}
      {progress !== undefined ? (
        <ProgressBar value={progress} tone={progress >= 100 ? "success" : "accent"} label={`${title} progress`} className="w-60" />
      ) : null}
    </>
  );
  const cls = `flex flex-col items-start gap-3 rounded-card border border-subtle p-5 ${quiet ? "bg-canvas" : "bg-surface"}`;
  return href ? (
    <Link href={href} className={`${cls} no-underline transition-colors duration-fast hover:border-control hover:bg-raised`}>
      {body}
    </Link>
  ) : (
    <div className={cls}>{body}</div>
  );
}
