import { buildSearchIndex } from "@/features/docs/content/search-index";

/** D09 search index: titles, headings (+ first paragraph) and glossary terms of every visible
 *  page, built from the .mdx at build time. The ⌘K overlay fetches it on first open. */
export const dynamic = "force-static";

export function GET() {
  return Response.json(buildSearchIndex());
}
