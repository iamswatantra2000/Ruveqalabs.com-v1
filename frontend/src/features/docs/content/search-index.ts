import { readFileSync } from "node:fs";
import path from "node:path";

import GithubSlugger from "github-slugger";
import matter from "gray-matter";

import { GLOSSARY_HREF, listGlossary, plainText } from "./glossary";
import { listDocs } from "./loader";
import { sectionById } from "./sections";

/** Build-time search index (D09): one record per page (title + description), per h2/h3
 *  (heading + the first paragraph under it) and per glossary term. Served as JSON by
 *  app/(docs)/docs/search-index.json/route.ts; the overlay fetches it on first open. */

export type SearchRecord = {
  /** Unique key, also the listbox option id. */
  id: string;
  /** Page href, with #heading for heading and term records. */
  href: string;
  /** Section label results are grouped under ("Quality intelligence"). */
  group: string;
  /** "Genealogy and traceability" or "Genealogy and traceability › Start and stop points". */
  title: string;
  snippet: string;
  kind: "page" | "heading" | "term";
  planned?: boolean;
};

const CONTENT_DIR = path.join(process.cwd(), "content", "docs");

function firstParagraphs(body: string): { depth: number; text: string; para: string }[] {
  const out: { depth: number; text: string; para: string }[] = [];
  const lines = body.split("\n");
  let current: { depth: number; text: string; para: string } | null = null;
  let inJsx = 0;
  for (const line of lines) {
    const h = /^(#{2,3})\s+(.*)$/.exec(line);
    if (h && inJsx === 0) {
      current = { depth: h[1]!.length, text: plainText(h[2] ?? ""), para: "" };
      out.push(current);
      continue;
    }
    // Folded help in a short guide: its question is a heading (components/help.tsx gives it the id).
    const help = /^<Help title="([^"]+)"/.exec(line);
    if (help) {
      current = { depth: 3, text: help[1]!, para: "" };
      out.push(current);
      continue;
    }
    // Skip component blocks (<Quiz>…</Quiz>, <Diagram …>) and callouts; keep plain paragraphs.
    if (/^\s*<[A-Z]\w*[^/>]*>\s*$/.test(line) && !/<\/\w+>\s*$/.test(line)) inJsx++;
    if (/^\s*<\/[A-Z]\w*>\s*$/.test(line)) inJsx = Math.max(0, inJsx - 1);
    if (!current || current.para || inJsx > 0) continue;
    const t = line.trim();
    if (!t || t.startsWith("<") || t.startsWith(">") || t.startsWith("|") || t.startsWith("#")) continue;
    current.para = plainText(t.replace(/^[-*]\s+|^\d+\.\s+/, ""));
  }
  return out;
}

export function buildSearchIndex(): SearchRecord[] {
  const records: SearchRecord[] = [];
  for (const doc of listDocs()) {
    const group = sectionById(doc.section)?.label ?? doc.section;
    const planned = doc.group === "roadmap";
    records.push({ id: `p:${doc.href}`, href: doc.href, group, title: doc.title, snippet: doc.description, kind: "page", planned });
    if (doc.href === GLOSSARY_HREF) continue;
    const raw = readFileSync(path.join(CONTENT_DIR, doc.section, `${doc.slug}.mdx`), "utf8");
    const slugger = new GithubSlugger();
    for (const h of firstParagraphs(matter(raw).content)) {
      const id = slugger.slug(h.text);
      if (h.text === "Further reading") continue;
      records.push({
        id: `h:${doc.href}#${id}`,
        href: `${doc.href}#${id}`,
        group,
        title: `${doc.title} › ${h.text}`,
        snippet: h.para,
        kind: "heading",
        planned,
      });
    }
  }
  for (const e of listGlossary()) {
    records.push({ id: `t:${e.id}`, href: `${GLOSSARY_HREF}#${e.id}`, group: "Reference", title: `Glossary › ${e.term}`, snippet: e.definition, kind: "term" });
  }
  return records;
}
