import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { GLOSSARY_HREF, listGlossary, shortTitle } from "@/features/docs/content/glossary";
import { getLearnTrack, TRACK_SIZE } from "@/features/docs/content/learn-track";
import { getDoc, getDocMeta, listDocs } from "@/features/docs/content/loader";
import { sectionById } from "@/features/docs/content/sections";
import type { DocMeta } from "@/features/docs/content/types";
import { ReadingTracker } from "@/features/docs/progress/provider";
import { DocHeader, HashWash } from "@/features/docs/shell/doc-chrome";
import { DocPageSkeleton } from "@/features/docs/shell/doc-skeleton";
import { GLOSSARY_COMPONENTS } from "@/features/docs/shell/glossary-list";
import { Breadcrumbs, Feedback, Pager, StatusPill, type Crumb, type PagerLink } from "@/features/docs/shell/parts";
import { DocsToc, TocDisclosure } from "@/features/docs/shell/toc";

type Props = {
  params: Promise<{ section: string; slug: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

// Only pages that exist (and are visible in this build) get a URL; anything else is the docs 404.
export const dynamicParams = false;

export function generateStaticParams() {
  return listDocs().map((d) => ({ section: d.section, slug: d.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { section, slug } = await params;
  const meta = getDocMeta(section, slug);
  return meta ? { title: meta.title, description: meta.description } : {};
}

function sectionHref(section: string): string {
  if (section === "learn") return "/docs/learn";
  return listDocs().find((d) => d.section === section)?.href ?? "/docs";
}

/** Prev/next: lessons follow the track (written lessons only; ends go back to the track);
 *  other pages follow their section's order (ends go to Docs home / the Learn track). */
function pagerFor(meta: DocMeta): { prev?: PagerLink; next?: PagerLink } {
  const track: PagerLink = { href: "/docs/learn", title: "Learn quality and MES" };
  if (meta.section === "learn") {
    const written = getLearnTrack()
      .flatMap((m) => m.lessons)
      .filter((l) => l.href);
    const i = written.findIndex((l) => l.href === meta.href);
    const prev = written[i - 1];
    const next = written[i + 1];
    return {
      prev: prev?.href ? { href: prev.href, title: shortTitle(prev.title) } : track,
      next: next?.href ? { href: next.href, title: shortTitle(next.title) } : track,
    };
  }
  const siblings = listDocs().filter((d) => d.section === meta.section);
  const i = siblings.findIndex((d) => d.href === meta.href);
  const prev = siblings[i - 1];
  const next = siblings[i + 1];
  return {
    prev: prev ? { href: prev.href, title: shortTitle(prev.title) } : { href: "/docs", title: "Docs home" },
    next: next ? { href: next.href, title: shortTitle(next.title) } : meta.section === "get-started" ? track : undefined,
  };
}

/** Every docs page: lesson / tutorial / explanation (D03, D04, D06, D07), glossary (D08) and
 *  planned overviews (D10). Shell = breadcrumbs, page header (type, time, goal), body, Feedback,
 *  pager; TOC with scroll-spy on the right (a disclosure in floor density, D13).
 *  `?state=loading` shows the skeleton, `?state=completed` the Done pill,
 *  `?state=feedback-sent` the Feedback thanks (fidelity only). */
export default async function DocPage({ params, searchParams }: Props) {
  const { section, slug } = await params;
  const sp = await searchParams;
  const state = typeof sp.state === "string" ? sp.state : undefined;
  if (state === "loading") return <DocPageSkeleton />;

  const meta = getDocMeta(section, slug);
  if (!meta) notFound();
  const isGlossary = meta.href === GLOSSARY_HREF;
  const isPlanned = section === "planned";
  const doc = await getDoc(section, slug, isGlossary ? GLOSSARY_COMPONENTS : undefined);
  if (!doc) notFound();
  const { content, headings, goal } = doc;

  const sectionLabel = isPlanned ? "Planned" : (sectionById(section)?.label ?? section);
  const crumbs: Crumb[] = [{ label: "Docs", href: "/docs" }, { label: sectionLabel, href: sectionHref(section) }, { label: meta.title }];
  const lessonNo = meta.type === "lesson" && section === "learn" ? meta.order : undefined;
  const eyebrow = isGlossary
    ? `${listGlossary().length} terms`
    : lessonNo
      ? `Lesson ${lessonNo} of ${TRACK_SIZE}`
      : undefined;
  const { prev, next } = pagerFor(meta);
  const showToc = !isGlossary && headings.length > 0;
  // Planned overviews show "Planned" instead of the type; their call to action is the feedback.
  const pill = isPlanned ? <StatusPill status="planned" /> : undefined;

  return (
    <div className="flex gap-docs-gap">
      <article className="flex w-docs-content min-w-0 shrink flex-col gap-4 [[data-density=floor]_&]:w-full">
        <ReadingTracker href={meta.href} />
        <HashWash />
        <Breadcrumbs items={crumbs} />
        <DocHeader
          href={meta.href}
          forceCompleted={state === "completed"}
          type={meta.type}
          pill={pill}
          eyebrow={eyebrow}
          title={meta.title}
          lead={meta.description}
          goal={goal}
          time={meta.time}
          updated={meta.updated}
        />
        {showToc ? <TocDisclosure headings={headings} defaultOpen={sp.toc === "open"} /> : null}
        <div className="docs-prose mt-2 [&_[data-docs-wash]]:bg-accent-subtle [&_:is(h2,h3)]:rounded-input [&_:is(h2,h3)]:transition-colors [&_:is(h2,h3)]:duration-slow">
          {content}
        </div>
        <div className="mt-2 flex flex-col gap-6">
          <Feedback href={meta.href} prompt={isPlanned ? "Would this help your plant?" : undefined} forceSent={state === "feedback-sent"} />
          {isPlanned || isGlossary ? null : <Pager prev={prev} next={next} />}
        </div>
      </article>
      {showToc ? <DocsToc headings={headings} /> : null}
    </div>
  );
}
