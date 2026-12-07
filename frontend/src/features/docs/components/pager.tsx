import { ArrowLeft, ArrowRight } from "lucide-react";
import Link from "next/link";

/** Docs/Pager (Figma 75:649). Show = Both, Previous only, Next only. Two equal-width cards; when
 *  only one shows, a spacer keeps it at half width on its own side. Label in Docs/Caption
 *  fg-muted with a 14 px arrow, title in Docs/H4. Hover = border-control + bg-raised. */
export type PagerLink = { href: string; title: string };

const CARD =
  "group flex min-h-docs-target min-w-0 flex-1 basis-0 flex-col gap-1 rounded-card border border-default px-5 py-4 no-underline transition-colors duration-fast hover:border-control hover:bg-raised";

export function Pager({ prev, next }: { prev?: PagerLink; next?: PagerLink }) {
  if (!prev && !next) return null;
  return (
    <nav aria-label="Previous and next page" className="flex max-w-docs-content items-start gap-4">
      {prev ? (
        <Link href={prev.href} rel="prev" className={`${CARD} items-start`}>
          <span className="flex items-center gap-2 type-docs-caption text-fg-muted">
            <ArrowLeft aria-hidden size={14} strokeWidth={1.5} className="transition-transform duration-fast ease-docs-out group-hover:-translate-x-0.5" />
            Previous
          </span>
          <span className="line-clamp-2 type-docs-h4 text-fg-primary">{prev.title}</span>
        </Link>
      ) : (
        <span aria-hidden className="flex-1 basis-0" />
      )}
      {next ? (
        <Link href={next.href} rel="next" className={`${CARD} items-end text-right`}>
          <span className="flex items-center gap-2 type-docs-caption text-fg-muted">
            Next
            <ArrowRight aria-hidden size={14} strokeWidth={1.5} className="transition-transform duration-fast ease-docs-out group-hover:translate-x-0.5" />
          </span>
          <span className="line-clamp-2 type-docs-h4 text-fg-primary">{next.title}</span>
        </Link>
      ) : (
        <span aria-hidden className="flex-1 basis-0" />
      )}
    </nav>
  );
}
