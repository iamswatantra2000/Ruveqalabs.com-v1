import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { listDocs } from "@/features/docs/content/loader";
import { SECTIONS, sectionById } from "@/features/docs/content/sections";
import { Breadcrumbs } from "@/features/docs/shell/parts";

type Props = { params: Promise<{ section: string }> };

export const dynamicParams = false;

export function generateStaticParams() {
  return SECTIONS.map((s) => ({ section: s.id }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const s = sectionById((await params).section);
  return s ? { title: s.label, description: s.blurb } : {};
}

/** Section landing page: the section's groups, each with its pages (title and description).
 *  Groups without a visible page are left out. */
export default async function SectionLanding({ params }: Props) {
  const section = sectionById((await params).section);
  if (!section) notFound();
  const docs = listDocs().filter((d) => d.section === section.id);
  const groups = section.groups.map((g) => ({ ...g, pages: docs.filter((d) => d.group === g.id) })).filter((g) => g.pages.length > 0);

  return (
    <div className="flex w-docs-content min-w-0 flex-col gap-10 [[data-density=floor]_&]:w-full">
      <header className="flex flex-col gap-2">
        <Breadcrumbs items={[{ label: "Docs", href: "/docs" }, { label: section.label }]} />
        <h1 className="type-docs-h1 text-fg-primary">{section.label}</h1>
        <p className="type-docs-lead text-fg-secondary">{section.blurb}</p>
      </header>
      {groups.map((g) => (
        <section key={g.id} aria-labelledby={`g-${g.id}`} className="flex flex-col gap-3">
          <h2 id={`g-${g.id}`} className="type-docs-h2 text-fg-primary">
            {g.label}
          </h2>
          <ul className="flex flex-col gap-3">
            {g.pages.map((p) => (
              <li key={p.href}>
                <Link
                  href={p.href}
                  className="flex flex-col gap-1 rounded-card border border-subtle bg-surface p-4 transition-colors duration-fast hover:border-default hover:bg-raised"
                >
                  <span className="type-docs-h4 text-fg-primary">{p.title}</span>
                  <span className="type-docs-small text-fg-secondary">{p.description}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
      <p className="type-docs-small text-fg-muted">More pages are added to this section as they are written.</p>
    </div>
  );
}
