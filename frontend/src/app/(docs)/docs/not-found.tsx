import { DocsNotFoundView } from "@/features/docs/shell/status-view";

/** Fallback D14 404 for a notFound() thrown while rendering a docs page. Unknown docs URLs
 *  normally never get here: the proxy rewrites them to /docs/page-not-found with status 404,
 *  which renders on the server (see that route). */
export default function DocsNotFound() {
  return <DocsNotFoundView />;
}
