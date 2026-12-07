import type { Metadata } from "next";

import { DocsNotFoundView } from "@/features/docs/shell/status-view";

export const metadata: Metadata = { title: "Page not found", robots: { index: false } };

/** D14 404 (Figma 91:681), server-rendered inside the docs shell. The proxy rewrites any
 *  unknown /docs URL here with HTTP 404 (the address bar keeps the URL the reader typed), because
 *  a notFound() thrown by a page only reaches the browser as a client-rendered fallback in
 *  Next 16. The view reads the typed path from usePathname. */
export default function DocsPageNotFound() {
  return <DocsNotFoundView />;
}
