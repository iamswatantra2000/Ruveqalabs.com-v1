import { readFileSync } from "node:fs";
import path from "node:path";

import matter from "gray-matter";

import { IS_DEV, listDocs } from "@/features/docs/content/loader";

import { buildCorpus, type CorpusPage } from "./prompt";

/** Server only. The pages Ask the docs may answer from: the loader's visible pages (published
 *  only in production; drafts too in `next dev`), body without frontmatter, [!TODO] stripped. */
const CONTENT_DIR = path.join(process.cwd(), "content", "docs");

let cached: { pages: CorpusPage[]; corpus: string } | undefined;

export function askContext(): { pages: CorpusPage[]; corpus: string } {
  // Content only changes with a deploy, so production builds it once per server instance;
  // dev rebuilds it on every question so edits to the .mdx show up straight away.
  if (cached && !IS_DEV) return cached;
  const pages = listDocs().map((d) => ({
    title: d.title,
    href: d.href,
    body: matter(readFileSync(path.join(CONTENT_DIR, d.section, `${d.slug}.mdx`), "utf8")).content,
  }));
  cached = { pages, corpus: buildCorpus(pages) };
  return cached;
}
