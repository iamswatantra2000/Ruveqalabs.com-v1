import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import matter from "gray-matter";
import { compileMDX } from "next-mdx-remote/rsc";
import { cache } from "react";
import remarkGfm from "remark-gfm";

import { docsMdxComponents } from "@/features/docs/components/mdx-map";

import { rank } from "./sections";
import { remarkDocs, type DocsCollect } from "./remark-docs";
import type { DocMeta, Frontmatter, Heading } from "./types";

/** Server only (reads the file system). Content lives in frontend/content/docs (README.md there). */
const CONTENT_DIR = path.join(process.cwd(), "content", "docs");

/** Draft and review pages show in `next dev` and are hidden in production builds;
 *  `[!TODO]` callouts follow the same rule. */
export const IS_DEV = process.env.NODE_ENV !== "production";

function isVisible(fm: Frontmatter): boolean {
  return IS_DEV || fm.status === "published";
}

function readMeta(section: string, file: string): DocMeta {
  const raw = readFileSync(path.join(CONTENT_DIR, section, file), "utf8");
  const fm = matter(raw).data as Frontmatter;
  // YAML turns `updated: 2026-12-06` into a Date; keep it as the ISO day string the UI expects.
  const updated = fm.updated as unknown;
  if (updated instanceof Date) fm.updated = updated.toISOString().slice(0, 10);
  const slug = file.replace(/\.mdx$/, "");
  return { ...fm, section, slug, href: `/docs/${section}/${slug}` };
}

/** Every visible page, sorted by section, then group (both in content/sections.ts order), then `order`. Cached per request. */
export const listDocs = cache((): DocMeta[] => {
  const docs: DocMeta[] = [];
  for (const section of readdirSync(CONTENT_DIR)) {
    const dir = path.join(CONTENT_DIR, section);
    if (!statSync(dir).isDirectory()) continue;
    for (const file of readdirSync(dir)) {
      if (!file.endsWith(".mdx")) continue;
      const meta = readMeta(section, file);
      if (isVisible(meta)) docs.push(meta);
    }
  }
  return docs.sort((a, b) => {
    const [as, ag] = rank(a.section, a.group);
    const [bs, bg] = rank(b.section, b.group);
    return as - bs || ag - bg || a.order - b.order;
  });
});

export function getDocMeta(section: string, slug: string): DocMeta | undefined {
  return listDocs().find((d) => d.section === section && d.slug === slug);
}

export type CompiledDoc = { meta: DocMeta; content: React.ReactElement; headings: Heading[]; goal?: string };

/** Compiles one page (MDX in an RSC via next-mdx-remote). Returns undefined for unknown or hidden pages. */
type MdxComponents = NonNullable<Parameters<typeof compileMDX>[0]["components"]>;

/** `components` lets one page swap an MDX component (the glossary page renders its own sorted,
 *  filterable list in place of the `<Entry>` blocks). Pass a module-level constant: the
 *  object identity is part of the cache key. */
export const getDoc = cache(async (section: string, slug: string, components?: MdxComponents): Promise<CompiledDoc | undefined> => {
  const meta = getDocMeta(section, slug);
  if (!meta) return undefined;
  const raw = readFileSync(path.join(CONTENT_DIR, section, `${slug}.mdx`), "utf8");
  const { content: body } = matter(raw);
  const collect: DocsCollect = { headings: [] };
  const { content } = await compileMDX({
    source: body,
    components: components ? { ...docsMdxComponents, ...components } : docsMdxComponents,
    options: {
      mdxOptions: {
        remarkPlugins: [remarkGfm, [remarkDocs, { collect, showTodo: IS_DEV }]],
        format: "mdx",
      },
    },
  });
  return { meta, content, headings: collect.headings, goal: collect.goal };
});
