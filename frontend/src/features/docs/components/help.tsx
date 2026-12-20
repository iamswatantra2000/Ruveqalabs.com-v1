import GithubSlugger from "github-slugger";
import { ChevronRight } from "lucide-react";
import type { ReactNode } from "react";

/** One folded answer in a short guide. Native <details>: keyboard, find-in-page and no script.
 *  The id matches the search index, and HashWash opens it when a search result lands here. */
export function Help({ title, open, children }: { title: string; open?: boolean; children: ReactNode }) {
  return (
    <details id={new GithubSlugger().slug(title)} open={open} className="group !mt-0 scroll-mt-28 border-b border-subtle transition-colors duration-slow">
      <summary className="flex min-h-14 cursor-pointer list-none items-center justify-between gap-4 rounded-input type-docs-small text-fg-primary group-open:font-semibold [&::-webkit-details-marker]:hidden [[data-density=floor]_&]:type-docs-floor-body [[data-density=floor]_&]:group-open:font-semibold">
        {title}
        <ChevronRight aria-hidden size={16} strokeWidth={1.5} className="shrink-0 text-fg-secondary transition-transform duration-fast group-open:rotate-90 motion-reduce:transition-none" />
      </summary>
      <div className="max-w-docs-prose pb-5 type-docs-small text-fg-secondary [[data-density=floor]_&]:type-docs-body">{children}</div>
    </details>
  );
}
