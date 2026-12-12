import Link from "next/link";

import { listDocs } from "@/features/docs/content/loader";
import { SECTIONS } from "@/features/docs/content/sections";
import { getWhatsNew } from "@/features/docs/content/whats-new";
import { ListPageSkeleton } from "@/features/docs/shell/doc-skeleton";
import { formatDate, SectionCard } from "@/features/docs/shell/parts";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

/** Docs home: one card per section (Ruveqalabs docs, Quality intelligence, MES intelligence)
 *  and the What's new rail. `?state=loading | error`. */
export default async function DocsHome({ searchParams }: Props) {
  const state = (await searchParams).state;
  if (state === "loading") return <ListPageSkeleton />;

  const docs = listDocs();

  if (state === "error") {
    // The section cards failed: fall back to a plain list of every page (flows.md D01 error).
    return (
      <div className="flex w-docs-content flex-col gap-6">
        <h1 className="type-docs-h1 text-fg-primary">Ruveqalabs Docs</h1>
        <p className="rounded-card border border-warning-border bg-warning-bg px-4 py-3 type-docs-small text-fg-secondary">
          Part of this page didn&apos;t load. Here is every page as a plain list.
        </p>
        <ul className="flex flex-col gap-2">
          {docs.map((d) => (
            <li key={d.href}>
              <Link href={d.href} className="type-docs-body text-accent-fg hover:underline">
                {d.title}
              </Link>
            </li>
          ))}
        </ul>
      </div>
    );
  }

  return (
    <div className="flex gap-docs-gap">
      <div className="flex w-docs-content min-w-0 flex-col gap-10 [[data-density=floor]_&]:w-full">
        <header className="flex flex-col gap-2">
          <p className="type-label text-fg-muted">Docs</p>
          <h1 className="type-docs-h1 text-fg-primary">Ruveqalabs Docs</h1>
          <p className="type-docs-lead text-fg-secondary">How to use Ruveqalabs, and the quality and MES knowledge behind it.</p>
        </header>

        <section aria-label="Sections" className="grid grid-cols-1 gap-4">
          {SECTIONS.map((s) => {
            const pages = docs.filter((d) => d.section === s.id);
            return (
              <SectionCard
                key={s.id}
                eyebrow={`${pages.length} ${pages.length === 1 ? "page" : "pages"}`}
                title={s.label}
                blurb={s.blurb}
                meta={s.groups
                  .filter((g) => pages.some((p) => p.group === g.id))
                  .map((g) => (
                    <span key={g.id}>{g.label}</span>
                  ))}
                href={`/docs/${s.id}`}
              />
            );
          })}
        </section>
      </div>

      <aside aria-labelledby="whats-new" className="ml-4 hidden w-docs-toc shrink-0 flex-col gap-3 xl:flex [[data-density=floor]_&]:hidden">
        <h2 id="whats-new" className="type-label text-fg-muted">
          What&apos;s new
        </h2>
        <ul className="flex flex-col gap-3">
          {getWhatsNew().map((n) => (
            <li key={n.title} className="border-l border-default pl-3">
              <Link href={n.href} className="flex flex-col gap-0.5 rounded-input">
                <span className="type-docs-caption text-fg-muted">{formatDate(n.date, false)}</span>
                <span className="type-docs-small text-fg-secondary hover:text-fg-primary">{n.title}</span>
              </Link>
            </li>
          ))}
        </ul>
      </aside>
    </div>
  );
}
