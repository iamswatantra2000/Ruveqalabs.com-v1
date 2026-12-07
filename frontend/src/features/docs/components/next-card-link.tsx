"use client";

import { ArrowRight, CircleCheck } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { markComplete, useLessonStatus } from "./progress-bridge";
import { useHydrated } from "./use-hydrated";

/** The clickable Next card. Following it marks this page complete; once complete, a line above
 *  the card says so. A plain link without JS. */
export function NextCardLink({ href, label, title, meta }: { href: string; label: string; title: string; meta?: string }) {
  const pathname = usePathname();
  const hydrated = useHydrated();
  const status = useLessonStatus(pathname);
  const done = hydrated && status === "done";

  return (
    <div data-docs-next className="flex max-w-docs-content flex-col gap-3">
      {done ? (
        <p className="!m-0 flex items-center gap-2 type-docs-small text-fg-secondary">
          <CircleCheck aria-hidden size={16} strokeWidth={1.5} className="text-success-fg" />
          Lesson complete · saved in this browser
        </p>
      ) : null}
      <Link
        href={href}
        onClick={() => markComplete(pathname)}
        className="group flex items-center gap-4 rounded-card border border-default bg-surface px-6 py-5 no-underline transition-colors duration-fast hover:border-control hover:bg-raised"
      >
        <span className="flex min-w-0 flex-1 flex-col gap-1">
          <span className="type-label text-fg-muted">{label}</span>
          <span className="type-docs-h3 text-fg-primary">{title}</span>
          {meta ? <span className="type-docs-caption text-fg-muted">{meta}</span> : null}
        </span>
        <ArrowRight
          aria-hidden
          size={20}
          strokeWidth={1.5}
          className="shrink-0 text-fg-muted transition-[color,translate] duration-fast ease-docs-out group-hover:translate-x-0.5 group-hover:text-accent-fg"
        />
      </Link>
    </div>
  );
}
