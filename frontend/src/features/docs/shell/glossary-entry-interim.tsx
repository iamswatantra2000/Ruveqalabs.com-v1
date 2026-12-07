/** INTERIM copy of Nisha's glossary Entry (D08, `components/glossary-entry.tsx`), see ./interim.tsx.
 *  Anchor heading with a copy-link "#", definition, "Used in" back-links (from Rohan's index). */
import Link from "next/link";
import type { ReactNode } from "react";

import { CopyLinkButton } from "@/features/docs/shell/glossary-browser";

export function GlossaryEntryView({
  id,
  term,
  usedIn,
  children,
}: {
  id: string;
  term: string;
  usedIn: { href: string; title: string }[];
  children: ReactNode;
}) {
  return (
    <section
      id={id}
      aria-labelledby={`${id}-h`}
      className="flex scroll-mt-[calc(var(--docs-topbar-h)+120px)] flex-col gap-3 border-b border-subtle pb-6 transition-colors duration-slow target:rounded-card target:bg-accent-subtle/40"
    >
      <h3 id={`${id}-h`} className="flex items-center gap-2 type-docs-h3 text-fg-primary">
        {term}
        <CopyLinkButton id={id} term={term} />
      </h3>
      <div className="max-w-docs-prose type-docs-body text-fg-secondary [&_a]:text-accent-fg [&_a]:underline [&_a]:decoration-strong [&_a]:underline-offset-3 [&_code]:rounded-docs-inline [&_code]:bg-sunken [&_code]:px-1 [&_code]:type-docs-code [&_strong]:font-semibold [&_strong]:text-fg-primary">
        {children}
      </div>
      {usedIn.length ? (
        <p className="flex flex-wrap items-center gap-x-2 type-docs-caption text-fg-muted">
          <span className="mr-1">Used in</span>
          {usedIn.map((u, i) => (
            <span key={u.href} className="flex items-center gap-2">
              {i > 0 ? <span aria-hidden>·</span> : null}
              <Link href={u.href} className="inline-flex min-h-6 items-center text-accent-fg hover:underline">
                {u.title}
              </Link>
            </span>
          ))}
        </p>
      ) : null}
    </section>
  );
}
