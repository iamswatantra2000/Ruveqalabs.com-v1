import { readFileSync } from "node:fs";
import path from "node:path";

import { listDocs } from "./loader";
import type { DocMeta } from "./types";

/** The Learn track (D02): 10 lessons in 3 modules. Written lessons come from the .mdx
 *  frontmatter (`section: learn`, `order`); lessons not written yet are listed here as
 *  Coming soon with the titles and blurbs the Figma track shows (82:1147). Server only. */

export type TrackLesson = {
  order: number;
  title: string;
  /** One-line card text (shorter than the page description). */
  blurb: string;
  /** Present when the lesson is written (and visible in this build). */
  href?: string;
  time?: string;
  /** Quiz id and question count, read from the .mdx. */
  quizId?: string;
  quizSize?: number;
};

export type TrackModule = { n: number; title: string; lessons: TrackLesson[] };

const MODULES: { n: number; title: string; orders: number[] }[] = [
  { n: 1, title: "Quality basics", orders: [1, 2, 3] },
  { n: 2, title: "Solving problems with 8D", orders: [4, 5, 6, 7] },
  { n: 3, title: "MES and traceability", orders: [8, 9, 10] },
];

/** Card blurbs per lesson order (Figma D02). Titles of written lessons come from frontmatter. */
const BLURBS: Record<number, { title: string; blurb: string }> = {
  1: { title: "What quality means on a production line", blurb: "Defects, specifications and the cost of a part that escapes." },
  2: { title: "Nonconformances and NCRs", blurb: "What an NCR records, who raises it, and what happens next." },
  3: { title: "Variation and specification limits", blurb: "Why no two parts are the same, and how limits decide good from bad." },
  4: { title: "The 8D method, D0 to D8", blurb: "The eight disciplines, what each asks of the team, and what done looks like." },
  5: { title: "Describing a problem with 5W2H and is / is not", blurb: "Turn a vague complaint into a sharp, measurable D2 description." },
  6: { title: "5-Why and the fishbone diagram", blurb: "List every possible cause, then dig down to the root cause." },
  7: { title: "Linked to is not caused by", blurb: "Why a factor that moves with a defect isn't always its cause." },
  8: { title: "What an MES is, and where it sits", blurb: "What an MES records, the ISA-95 levels, and what Ruveqalabs reads." },
  9: { title: "Genealogy and traceability", blurb: "Trace a part backward and a lot forward; keep the suspect range small." },
  10: { title: "Serialised and lot-based production", blurb: "How the way parts are identified sets how tight a range can be." },
};

export const TRACK_SIZE = 10;
export const TRACK_TITLE = "Learn quality and MES";
export const TRACK_LEAD =
  "Ten short lessons on solving quality problems and reading MES data, built around one real-looking defect: cracked brackets from Line 3.";

const CONTENT_DIR = path.join(process.cwd(), "content", "docs");

/** Quiz id and number of questions in a page, or undefined if it has no quiz. */
export function quizOf(doc: Pick<DocMeta, "section" | "slug">): { quizId: string; quizSize: number } | undefined {
  const raw = readFileSync(path.join(CONTENT_DIR, doc.section, `${doc.slug}.mdx`), "utf8");
  const id = /<Quiz\s+id="([^"]+)"/.exec(raw)?.[1];
  if (!id) return undefined;
  return { quizId: id, quizSize: (raw.match(/<Question\b/g) ?? []).length };
}

export function getLearnTrack(): TrackModule[] {
  const written = listDocs().filter((d) => d.section === "learn");
  return MODULES.map((m) => ({
    n: m.n,
    title: m.title,
    lessons: m.orders.map((order) => {
      const doc = written.find((d) => d.order === order);
      const base = BLURBS[order] ?? { title: `Lesson ${order}`, blurb: "" };
      if (!doc) return { order, ...base };
      return { order, title: doc.title, blurb: base.blurb, href: doc.href, time: doc.time, ...quizOf(doc) };
    }),
  }));
}

/** Lesson by href (for "Lesson 4 of 10" eyebrows and pagers). */
export function lessonByHref(href: string): TrackLesson | undefined {
  return getLearnTrack()
    .flatMap((m) => m.lessons)
    .find((l) => l.href === href);
}

/** Minutes in a "10 min" string. */
export function minutes(time?: string): number {
  return Number(/\d+/.exec(time ?? "")?.[0] ?? 0);
}
