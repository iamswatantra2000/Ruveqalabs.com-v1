import { getLearnTrack } from "@/features/docs/content/learn-track";
import { listDocs } from "@/features/docs/content/loader";
import { NAV_GROUPS, SECTIONS, type NavGroup } from "@/features/docs/content/sections";

/** One page under a section (lessons carry their track order; Coming soon ones have no href). */
export type NavLesson = { title: string; href?: string; order: number };
export type NavSection = {
  id: string;
  label: string;
  /** Where the section row links: Learn → the track, Academy → progress, others → first page. */
  href: string | null;
  /** Muted row with a "Soon" pill (Academy is P2; planned modules are overviews only). */
  soon: boolean;
  /** Learn only: the 10 lessons, shown while a lesson page is open (Figma Nav lesson 96:7086). */
  lessons: NavLesson[];
};
export type NavModel = { group: NavGroup; sections: NavSection[] }[];

/** Builds the left nav from README.md's section order and the visible pages. Server only. */
export function buildNavModel(): NavModel {
  const docs = listDocs();
  const lessons = getLearnTrack().flatMap((m) => m.lessons.map((l) => ({ title: l.title, href: l.href, order: l.order })));
  return NAV_GROUPS.map((group) => ({
    group,
    sections: SECTIONS.filter((s) => s.group === group).map((s) => {
      const pages = docs.filter((d) => d.section === s.id);
      const href = s.id === "learn" ? "/docs/learn" : s.id === "academy" ? "/docs/academy" : (pages[0]?.href ?? null);
      return { id: s.id, label: s.label, href, soon: s.id === "academy" || s.id === "planned", lessons: s.id === "learn" ? lessons : [] };
    }),
  }));
}
