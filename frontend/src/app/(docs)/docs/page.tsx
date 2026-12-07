import { Clock, FileSearch, Info, Target } from "lucide-react";
import Link from "next/link";

import { GLOSSARY_HREF, listGlossary, shortTitle } from "@/features/docs/content/glossary";
import { getLearnTrack } from "@/features/docs/content/learn-track";
import { listDocs } from "@/features/docs/content/loader";
import { SECTIONS } from "@/features/docs/content/sections";
import { getWhatsNew } from "@/features/docs/content/whats-new";
import { HomeContinue, StartHereCard, type HomeLesson } from "@/features/docs/home/home-progress";
import { ListPageSkeleton } from "@/features/docs/shell/doc-skeleton";
import { formatDate, SectionCard } from "@/features/docs/shell/parts";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

const JOBS = [
  { title: "Run your first 8D", href: "/docs/get-started/quick-start", Icon: Target },
  { title: "Learn the 8D method", href: "/docs/learn/8d-method", Icon: Info },
  { title: "Trace a suspect lot", href: "/docs/learn/genealogy-and-traceability", Icon: FileSearch },
] as const;

const TYPE_WORD: Record<string, string> = { tutorial: "Tutorial", lesson: "Lesson", explanation: "Explanation", "how-to": "How-to" };

/** D01 Docs home (Figma 81:2 returning / 81:404 first visit). Continue card, "What do you need
 *  to do today?" jobs row, "Browse the docs" section cards (incl. Planned and Coming soon), and
 *  the What's new rail. `?state=first-visit | loading | error`. */
export default async function DocsHome({ searchParams }: Props) {
  const state = (await searchParams).state;
  if (state === "loading") return <ListPageSkeleton />;

  const docs = listDocs();
  const lessons: HomeLesson[] = getLearnTrack()
    .flatMap((m) => m.lessons)
    .filter((l): l is typeof l & { href: string } => Boolean(l.href))
    .map((l) => ({ href: l.href, title: l.title, order: l.order, time: l.time }));
  const guides = docs.filter((d) => d.section === "get-started");
  const quickStart = docs.find((d) => d.href === "/docs/get-started/quick-start");
  const planned = docs.filter((d) => d.section === "planned");
  const lookUp = docs.filter((d) => ["reference", "whats-new", "help"].includes(d.section));
  const productSections = SECTIONS.filter((s) => s.group === "Using Ruveqalabs today");
  const productPages = docs.filter((d) => productSections.some((s) => s.id === d.section));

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
          <p className="type-docs-lead text-fg-secondary">Learn the product, and the quality and MES methods behind it.</p>
        </header>

        <HomeContinue lessons={lessons} quickStart={{ href: quickStart?.href ?? "/docs/learn", time: quickStart?.time }} />

        <section aria-labelledby="jobs" className="flex flex-col gap-4">
          <h2 id="jobs" className="type-docs-h2 text-fg-primary">
            What do you need to do today?
          </h2>
          <ul className="grid grid-cols-4 gap-3 [[data-density=floor]_&]:grid-cols-2">
            {JOBS.map((j) => {
              const doc = docs.find((d) => d.href === j.href);
              if (!doc) return null;
              return (
                <li key={j.href} className="flex">
                  <Link
                    href={j.href}
                    className="flex min-h-[138px] flex-1 flex-col items-start gap-2.5 rounded-card border border-subtle bg-surface p-4 transition-colors duration-fast hover:border-default hover:bg-raised"
                  >
                    <j.Icon aria-hidden size={16} strokeWidth={1.5} className="text-accent-fg" />
                    <span className="type-docs-h4 text-fg-primary">{j.title}</span>
                    <span className="type-docs-caption text-fg-muted">
                      {TYPE_WORD[doc.type] ?? doc.type}
                      {doc.time ? ` · ${doc.time}` : ""}
                    </span>
                  </Link>
                </li>
              );
            })}
            <li className="flex min-h-[138px] flex-col gap-2.5 rounded-card border border-subtle bg-surface p-4">
              <span className="type-docs-h4 text-fg-primary">Set up your plant</span>
              <span className="type-docs-caption text-fg-muted">Coming soon</span>
            </li>
          </ul>
        </section>

        <section aria-labelledby="browse" className="flex flex-col gap-4">
          <h2 id="browse" className="type-docs-h2 text-fg-primary">
            Browse the docs
          </h2>
          <div className="grid grid-cols-2 gap-6">
            <StartHereCard
              lessons={lessons}
              guides={guides.length}
              firstGuide={{ href: guides[0]?.href ?? "/docs", title: shortTitle(guides[0]?.title ?? "Get started") }}
            />
            <SectionCard
              eyebrow="Using Ruveqalabs today"
              status="coming-soon"
              title="Product guides"
              blurb="NCRs and 8Ds, data and imports, documents, floor tablet, administration, audit and trust."
              meta={<span>{productPages.length ? `${productPages.length} pages` : "Pages coming soon"}</span>}
              href={productPages[0]?.href}
            />
            <SectionCard
              eyebrow="Planned"
              status="planned"
              title="Planned modules"
              blurb="One overview per sub-application, such as Ask the MES and SPC Drift Early Warning."
              meta={<span>{`${planned.length} overview${planned.length === 1 ? "" : "s"} so far: ${planned.map((p) => p.title).join(", ")}`}</span>}
              href={planned[0]?.href}
              muted
            />
            <SectionCard
              eyebrow="Look things up"
              status="not-started"
              title="Reference and help"
              blurb={`The glossary of ${listGlossary().length} terms, what's new, and help.`}
              meta={
                <>
                  <span className="flex items-center gap-2">
                    <Clock aria-hidden size={14} strokeWidth={1.5} />
                    {lookUp.length} {lookUp.length === 1 ? "page" : "pages"}
                  </span>
                  <span>Glossary first</span>
                </>
              }
              href={GLOSSARY_HREF}
            />
          </div>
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
