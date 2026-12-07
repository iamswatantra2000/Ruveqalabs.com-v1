import { readFileSync } from "node:fs";
import path from "node:path";

import { getLearnTrack, quizOf } from "@/features/docs/content/learn-track";
import { listDocs } from "@/features/docs/content/loader";
import { AcademyView, type AcademyItem, type AcademyPath } from "@/features/docs/academy/academy-view";
import { ListPageSkeleton } from "@/features/docs/shell/doc-skeleton";
import { Breadcrumbs } from "@/features/docs/shell/parts";
import { hasSessionCookie } from "@/lib/auth/session";

export const metadata = { title: "Academy" };

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

function stepCount(section: string, slug: string): { id: string; total: number } | undefined {
  const raw = readFileSync(path.join(process.cwd(), "content", "docs", section, `${slug}.mdx`), "utf8");
  const id = /<Steps\s+id="([^"]+)"/.exec(raw)?.[1];
  return id ? { id, total: (raw.match(/<Step\s/g) ?? []).length } : undefined;
}

/** D11 Academy progress (P2). `?state=empty | in-progress | complete | visitor | loading | error`
 *  (`empty`/`complete` are progress presets; `visitor` forces the signed-out copy). */
export default async function Academy({ searchParams }: Props) {
  const state = (await searchParams).state;
  if (state === "loading") return <ListPageSkeleton />;
  const signedIn = state === "visitor" ? false : await hasSessionCookie();
  const guides: AcademyItem[] = listDocs()
    .filter((d) => d.section === "get-started")
    .map((d) => {
      const steps = stepCount(d.section, d.slug);
      return { title: d.title, href: d.href, ...(steps ? { steps } : quizOf(d)) };
    });
  const [, m2, m3] = getLearnTrack();
  const lessonItems = (m: typeof m2): AcademyItem[] =>
    (m?.lessons ?? []).map((l) => ({ title: l.title, order: l.order, href: l.href, quizId: l.quizId, quizSize: l.quizSize }));
  const paths: AcademyPath[] = [
    { id: "get-started", title: "Get started", blurb: "What Ruveqalabs is and your first 8D in the demo plant.", badge: "Getting started", items: guides, unit: "pages" },
    { id: "8d", title: "Solve a problem with 8D", blurb: "The method, the problem statement and root cause, with the bracket case.", badge: "8D path", items: lessonItems(m2), unit: "lessons" },
    { id: "trace", title: "MES and traceability", blurb: "Where the data comes from and how to trace a part or a lot.", badge: "Traceability path", items: lessonItems(m3), unit: "lessons" },
  ];
  return (
    <div className="flex max-w-docs-wide flex-col gap-4">
      <Breadcrumbs items={[{ label: "Docs", href: "/docs" }, { label: "Academy" }]} />
      <h1 className="mt-2 -mb-1 type-docs-h1 text-fg-primary">Your progress</h1>
      <AcademyView paths={paths} signedIn={signedIn} forceError={state === "error"} />
    </div>
  );
}
