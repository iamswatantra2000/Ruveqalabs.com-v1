import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import { cache } from "react";

import { listDocs } from "./loader";

/** Glossary data, read from content/docs/reference/glossary.mdx `<Entry id term>` blocks.
 *  Server only. Used by Term popovers (definition), the glossary page (sorted list, A–Z,
 *  "Used in" back-links) and search. */

export type GlossaryEntry = {
  id: string;
  term: string;
  /** Plain text (Markdown links and emphasis removed), for popovers and search. */
  definition: string;
  /** The entry body as written (inline Markdown), for the glossary page. */
  markdown: string;
};

export type UsedIn = { href: string; title: string };

const CONTENT_DIR = path.join(process.cwd(), "content", "docs");
export const GLOSSARY_HREF = "/docs/reference/glossary";

const ENTRY = /<Entry\s+id="([^"]+)"\s+term="([^"]+)"\s*>([\s\S]*?)<\/Entry>/g;

export function plainText(md: string): string {
  return md
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/<Term[^>]*>([\s\S]*?)<\/Term>/g, "$1")
    .replace(/<[^>]+>/g, "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\s+/g, " ")
    .trim();
}

export const listGlossary = cache((): GlossaryEntry[] => {
  const raw = readFileSync(path.join(CONTENT_DIR, "reference", "glossary.mdx"), "utf8");
  const entries: GlossaryEntry[] = [];
  for (const m of raw.matchAll(ENTRY)) {
    const [, id = "", term = "", body = ""] = m;
    entries.push({ id, term, markdown: body.trim(), definition: plainText(body) });
  }
  return entries;
});

/** Sorted A–Z by term; terms starting with a digit sort first under "#". */
export function sortedGlossary(): GlossaryEntry[] {
  return [...listGlossary()].sort((a, b) => a.term.localeCompare(b.term, "en", { numeric: true, sensitivity: "base" }));
}

export function glossaryLetter(term: string): string {
  const c = term.charAt(0).toUpperCase();
  return /[A-Z]/.test(c) ? c : "#";
}

/** Contract for Term (build-plan §9). Throws on an unknown id so a typo in a page fails the
 *  build (and shows in dev) instead of rendering a dead popover. */
export function getGlossaryEntry(id: string): { id: string; term: string; definition: string } {
  const entry = listGlossary().find((e) => e.id === id);
  if (!entry) {
    throw new Error(`Unknown glossary term id "${id}". Add an <Entry id="${id}"> to content/docs/reference/glossary.mdx or fix the <Term id>.`);
  }
  return { id: entry.id, term: entry.term, definition: entry.definition };
}

/** Term id → pages that use it, from `<Term id="…">` in every visible page except the glossary. */
const termUsage = cache((): Map<string, UsedIn[]> => {
  const usage = new Map<string, UsedIn[]>();
  const visible = new Map(listDocs().map((d) => [d.href, d]));
  for (const section of readdirSync(CONTENT_DIR)) {
    const dir = path.join(CONTENT_DIR, section);
    if (!statSync(dir).isDirectory()) continue;
    for (const file of readdirSync(dir)) {
      if (!file.endsWith(".mdx")) continue;
      const href = `/docs/${section}/${file.replace(/\.mdx$/, "")}`;
      const doc = visible.get(href);
      if (!doc || href === GLOSSARY_HREF) continue;
      const raw = readFileSync(path.join(dir, file), "utf8");
      const ids = new Set([...raw.matchAll(/<Term\s+id="([^"]+)"/g)].map((m) => m[1] ?? ""));
      for (const id of ids) {
        const list = usage.get(id) ?? [];
        list.push({ href, title: shortTitle(doc.title) });
        usage.set(id, list);
      }
    }
  }
  return usage;
});

export function getGlossaryUsedIn(id: string): UsedIn[] {
  return termUsage().get(id) ?? [];
}

/** "Quick start: your first 8D with the demo plant" → "Quick start". */
export function shortTitle(title: string): string {
  return title.split(":")[0]?.trim() ?? title;
}
