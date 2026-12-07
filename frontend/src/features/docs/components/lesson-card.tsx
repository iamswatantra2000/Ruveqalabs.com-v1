import { Clock } from "lucide-react";
import Link from "next/link";

import { ProgressBar } from "./progress-bar";
import { StatusPill, type DocsStatus } from "./status-pill";

/** Docs/Lesson card (Figma 76:700). Same props as the shell's interim copy. Coming soon /
 *  Planned cards sit on bg-canvas with a secondary title and no link. */
export function LessonCard({
  eyebrow,
  status,
  title,
  blurb,
  time,
  quiz,
  progress,
  href,
}: {
  eyebrow: string;
  status: DocsStatus;
  title: string;
  blurb: string;
  time?: string;
  quiz?: string;
  /** 0–100; omitted for Coming soon. */
  progress?: number;
  href?: string;
}) {
  const muted = status === "coming-soon" || status === "planned";
  const body = (
    <>
      <span className="flex w-full items-center justify-between gap-2">
        <span className="type-label text-fg-muted">{eyebrow}</span>
        <StatusPill status={status} />
      </span>
      <span className={`type-docs-h4 ${muted ? "text-fg-secondary" : "text-fg-primary"}`}>{title}</span>
      <span className="type-docs-small text-fg-secondary">{blurb}</span>
      {time || quiz ? (
        <span className="flex items-center gap-3 type-docs-caption text-fg-muted">
          {time ? (
            <span className="flex items-center gap-1.5">
              <Clock aria-hidden size={14} strokeWidth={1.5} />
              {time}
            </span>
          ) : null}
          {quiz ? <span>{quiz}</span> : null}
        </span>
      ) : (
        // Figma 76:700: a card with no meta (Coming soon) still ends 28 px below its text.
        <span aria-hidden className="h-4" />
      )}
      {progress !== undefined && (status === "in-progress" || status === "done") ? (
        <ProgressBar value={progress} label={`${title} progress`} />
      ) : muted ? null : (
        // …and a not-started lesson ends 14 px below its meta row (Figma D02 lesson 7).
        <span aria-hidden className="h-0.5" />
      )}
    </>
  );
  const cls = `flex min-h-47 flex-col items-start gap-3 rounded-card border border-subtle p-5 ${muted ? "bg-canvas" : "bg-surface"}`;
  return href && !muted ? (
    <Link href={href} className={`${cls} no-underline transition-colors duration-fast hover:border-control hover:bg-raised`}>
      {body}
    </Link>
  ) : (
    <div className={cls}>{body}</div>
  );
}
