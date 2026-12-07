import { getLearnTrack, TRACK_LEAD, TRACK_SIZE, TRACK_TITLE } from "@/features/docs/content/learn-track";
import { TrackView } from "@/features/docs/learn/track-view";
import { ListPageSkeleton } from "@/features/docs/shell/doc-skeleton";
import { Breadcrumbs } from "@/features/docs/shell/parts";
import { hasSessionCookie } from "@/lib/auth/session";

export const metadata = { title: TRACK_TITLE };

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

/** D02 Learn track. Modules and lessons from frontmatter order, Coming soon cards for lessons
 *  not written yet (1–3, 10), progress from this browser.
 *  `?state=no-progress | all-done | storage-blocked | loading`. */
export default async function LearnTrack({ searchParams }: Props) {
  if ((await searchParams).state === "loading") return <ListPageSkeleton />;
  const modules = getLearnTrack();
  const signedIn = await hasSessionCookie();
  const header = (
    <header className="flex flex-col gap-2">
      <Breadcrumbs items={[{ label: "Docs", href: "/docs" }, { label: TRACK_TITLE }]} />
      <p className="type-label text-fg-muted">Learn track · {TRACK_SIZE} lessons</p>
      <h1 className="type-docs-h1 text-fg-primary">{TRACK_TITLE}</h1>
      <p className="type-docs-lead text-fg-secondary">{TRACK_LEAD}</p>
    </header>
  );
  return <TrackView modules={modules} signedIn={signedIn} header={header} />;
}
