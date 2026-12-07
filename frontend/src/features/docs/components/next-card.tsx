import Link from "next/link";
import type { ReactNode } from "react";

import { NextCardLink } from "./next-card-link";
import { StatusPill } from "./status-pill";

/** <Next href> (Docs/Next 75:600). Async server component: looks the target up so the card can
 *  show "Lesson 5 · 10 min", or the Coming soon state when the page isn't written (or is hidden
 *  in this build). The loader is imported lazily because the loader imports this map
 *  (loader → mdx-map → next-card). Clicking marks the current page complete (client leaf). */
export async function Next({ href, children }: { href?: string; children?: ReactNode }) {
  const [{ listDocs }, { lessonByHref }] = await Promise.all([
    import("@/features/docs/content/loader"),
    import("@/features/docs/content/learn-track"),
  ]);
  const doc = href ? listDocs().find((d) => d.href === href) : undefined;
  const title = doc?.title ?? (typeof children === "string" ? children : undefined) ?? "Next";

  if (!doc) {
    return (
      <div data-docs-next className="flex max-w-docs-content flex-col gap-2 rounded-card border border-subtle bg-canvas px-6 py-5">
        <span className="flex items-center justify-between gap-3">
          <span className="type-label text-fg-muted">Next lesson</span>
          <StatusPill status="coming-soon" />
        </span>
        <span className="type-docs-h3 text-fg-secondary">{children ?? title}</span>
        <Link href="/docs/learn" className="self-start rounded-input type-docs-small text-accent-fg hover:underline">
          See the whole Learn track
        </Link>
      </div>
    );
  }

  const lesson = lessonByHref(doc.href);
  const meta = [lesson ? `Lesson ${lesson.order}` : undefined, doc.time].filter(Boolean).join(" · ");
  return (
    <NextCardLink href={doc.href} label={lesson ? "Next lesson" : "Next"} title={doc.title} meta={meta || undefined} />
  );
}
