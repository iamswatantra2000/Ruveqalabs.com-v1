"use client";

import { ChevronRight } from "lucide-react";
import Link from "next/link";
import { Fragment, useState } from "react";

import { useHydrated } from "./use-hydrated";

/** Docs/Breadcrumbs (Figma 67:1093; floor 92:6121–92:6145). There are 2–4 levels. Links are
 *  fg-muted and the current page is fg-secondary, with 12 px chevrons in between. Docs/Caption,
 *  or Docs/Body at 48 px in floor density.
 *  Truncated: once hydrated, the levels between the first and the last collapse to a "…" button
 *  that expands them. This happens always for more than 4 levels, and on narrow screens for 3 or
 *  4. Without JS every level shows. */
export type Crumb = { label: string; href?: string };

export function Breadcrumbs({ items }: { items: Crumb[] }) {
  const hydrated = useHydrated();
  const [expanded, setExpanded] = useState(false);
  const middle = items.length > 2;
  const collapse = hydrated && middle && !expanded;
  // Above 4 levels collapse everywhere; 3–4 levels collapse only below sm.
  const hideMiddle = collapse ? (items.length > 4 ? "hidden" : "max-sm:hidden") : "";
  const showEllipsis = collapse ? (items.length > 4 ? "flex" : "hidden max-sm:flex") : "hidden";

  const chevron = <ChevronRight aria-hidden size={12} strokeWidth={1.5} className="shrink-0 text-fg-muted" />;
  return (
    <nav aria-label="Breadcrumbs">
      <ol className="m-0 flex list-none flex-wrap items-center gap-x-2 gap-y-1 p-0 type-docs-caption [[data-density=floor]_&]:min-h-12 [[data-density=floor]_&]:type-docs-body">
        {items.map((c, i) => {
          const last = i === items.length - 1;
          const isMiddle = i > 0 && !last;
          return (
            <Fragment key={`${c.label}-${i}`}>
              {i === 1 && middle ? (
                <li className={`m-0 items-center gap-2 ${showEllipsis}`}>
                  <button
                    type="button"
                    aria-label={`Show ${items.length - 2} more ${items.length - 2 === 1 ? "level" : "levels"}`}
                    onClick={() => setExpanded(true)}
                    className="inline-flex min-h-6 items-center rounded-input px-1 text-fg-muted transition-colors duration-fast hover:text-fg-primary [[data-density=floor]_&]:min-h-docs-target"
                  >
                    …
                  </button>
                  {chevron}
                </li>
              ) : null}
              <li className={`m-0 flex min-w-0 items-center gap-2 ${isMiddle ? hideMiddle : ""}`}>
                {c.href && !last ? (
                  <Link
                    href={c.href}
                    className="inline-flex items-center rounded-input text-fg-muted no-underline transition-colors duration-fast hover:text-fg-primary [[data-density=floor]_&]:min-h-docs-target"
                  >
                    {c.label}
                  </Link>
                ) : (
                  <span aria-current={last ? "page" : undefined} className={`truncate ${last ? "text-fg-secondary" : "text-fg-muted"}`}>
                    {c.label}
                  </span>
                )}
                {last ? null : chevron}
              </li>
            </Fragment>
          );
        })}
      </ol>
    </nav>
  );
}
