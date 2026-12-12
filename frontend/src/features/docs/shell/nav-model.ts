import { listDocs } from "@/features/docs/content/loader";
import { SECTIONS } from "@/features/docs/content/sections";

export type NavPage = { title: string; href: string };
export type NavGroup = { id: string; label: string; pages: NavPage[] };
export type NavSection = { id: string; label: string; href: string; groups: NavGroup[] };
export type NavModel = NavSection[];

/** Builds the left nav: the three sections, each with its groups and their visible pages.
 *  Groups without a visible page are left out (decisions.md, 2026-12-12). Server only. */
export function buildNavModel(): NavModel {
  const docs = listDocs();
  return SECTIONS.map((s) => ({
    id: s.id,
    label: s.label,
    href: `/docs/${s.id}`,
    groups: s.groups
      .map((g) => ({
        id: g.id,
        label: g.label,
        pages: docs.filter((d) => d.section === s.id && d.group === g.id).map((d) => ({ title: d.title, href: d.href })),
      }))
      .filter((g) => g.pages.length > 0),
  }));
}
