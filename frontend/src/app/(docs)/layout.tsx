import type { Metadata } from "next";
import { DENSITY_SCRIPT, DOCS_ROOT_ID } from "@/features/docs/shell/density";
import { DocsProviders } from "@/features/docs/shell/docs-providers";
import { DocsLeftNav } from "@/features/docs/shell/left-nav";
import { buildNavModel } from "@/features/docs/shell/nav-model";
import { DocsTopBar } from "@/features/docs/shell/top-bar";
import { hasSessionCookie } from "@/lib/auth/session";

export const metadata: Metadata = {
  title: { default: "Docs", template: "%s · Ruveqalabs Docs" },
};

/** Docs shell: own top bar (56) + left nav (264) + content; not the app's rail, so visitors can
 *  read without an account. Floor density (≤ 1024 px or ?density=floor, D13) is set on the root
 *  before first paint. Public route; in production the waitlist proxy still hides it until launch. */
export default async function DocsLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const signedIn = await hasSessionCookie();
  const model = buildNavModel();
  return (
    <div
      id={DOCS_ROOT_ID}
      suppressHydrationWarning
      className="min-h-dvh bg-canvas text-fg-primary"
    >
      <script dangerouslySetInnerHTML={{ __html: DENSITY_SCRIPT }} />
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-button focus:bg-raised focus:px-3 focus:py-2"
      >
        Skip to content
      </a>
      {/* No Suspense around the shell: a notFound() in a page must not be caught by a boundary
          above it, or the 404 streams with HTTP 200. Docs render per request (cookies), so
          useSearchParams needs no boundary here. */}
      <DocsProviders>
        <DocsTopBar signedIn={signedIn} model={model} />
        <div className="flex">
          <DocsLeftNav model={model} />
          <main
            id="main"
            className="min-w-0 flex-1 pt-docs-pad-top pb-docs-pad-bottom pl-docs-gap [[data-density=floor]_&]:px-8 [[data-density=floor]_&]:pt-8"
          >
            {children}
          </main>
        </div>
      </DocsProviders>
    </div>
  );
}
