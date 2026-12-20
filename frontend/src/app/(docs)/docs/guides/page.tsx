import type { Metadata } from "next";
import Link from "next/link";

import { listDocs } from "@/features/docs/content/loader";
import { SECTIONS } from "@/features/docs/content/sections";
import { BigSearch } from "@/features/docs/search/big-search";

export const metadata: Metadata = { title: "All guides", description: "Every Ruveqalabs guide in one list." };

const TITLES: Record<string, string> = { product: "Use Ruveqalabs", quality: "Understand quality", mes: "Understand plant data" };

/** All guides (Figma DS8): every visible page, in three plain lists. */
export default function AllGuides() {
  const docs = listDocs();
  return (
    <div className="mx-auto flex w-full max-w-[1120px] flex-col gap-16 pt-10">
      <header className="flex flex-col items-center gap-7">
        <h1 className="type-docs-question text-fg-primary">All guides</h1>
        <BigSearch />
      </header>
      <div className="grid gap-x-16 gap-y-10 md:grid-cols-3">
        {SECTIONS.map((s) => (
          <section key={s.id} aria-labelledby={`s-${s.id}`}>
            <h2 id={`s-${s.id}`} className="pb-3 type-docs-h3 text-fg-primary">
              {TITLES[s.id] ?? s.label}
            </h2>
            <ul className="flex flex-col gap-1">
              {docs
                .filter((d) => d.section === s.id)
                .map((d) => (
                  <li key={d.href}>
                    <Link href={d.href} className="flex min-h-10 items-center rounded-input py-1.5 type-docs-body text-fg-secondary hover:text-accent-fg [[data-density=floor]_&]:min-h-docs-target">
                      {d.title}
                    </Link>
                  </li>
                ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
