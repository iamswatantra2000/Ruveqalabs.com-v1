import { NextResponse, type NextRequest } from "next/server";

import { CASE_STEPS, stepHref } from "@/features/docs/case/steps";
import { DOCS_LIVE } from "@/lib/docs-live";
import { SITE_ONLY } from "@/lib/site-mode";

/** Site-only mode (lib/site-mode.ts): visitors see the landing page at "/" and the public docs.
 *  Open: "/", "/about", /api/waitlist (the landing page's "Book a demo" request), /docs and /docs/*
 *  (draft pages stay hidden in production by the docs loader), and /api/docs/* (docs feedback
 *  and Ask the docs). Closed: the dev-only docs routes (/docs/dev/*, /docs/dev-states/*). Every
 *  other page redirects to "/"; every other API answers 404. */
const OPEN = new Set(["/", "/about", "/api/waitlist"]);

function isOpen(path: string): boolean {
  if (OPEN.has(path)) return true;
  // Docs are not public yet (lib/docs-live.ts): every /docs page and docs API is closed.
  if (!DOCS_LIVE && (path === "/docs" || path.startsWith("/docs/") || path.startsWith("/api/docs/"))) return false;
  if (path.startsWith("/api/docs/")) return true;
  if (path.startsWith("/docs/dev/") || path === "/docs/dev" || path.startsWith("/docs/dev-states")) return false;
  return path === "/docs" || path.startsWith("/docs/");
}

// ---- Docs 404 -------------------------------------------------------------------------------
// Unknown /docs URLs are rewritten to /docs/page-not-found with HTTP 404, so the docs 404 is
// server-rendered in the docs shell (a notFound() thrown by a page is only client-rendered in
// Next 16). Known pages come from the build's search index (visible pages only, so drafts stay
// 404 in production); if the index can't be read, the request passes through unchanged.
const IS_DEV = process.env.NODE_ENV !== "production";
const DOCS_ROUTES = new Set(["/docs", "/docs/product", "/docs/quality", "/docs/mes", "/docs/ask", "/docs/guides", "/docs/case", ...CASE_STEPS.map((s) => stepHref(s.slug)), "/docs/search-index.json", "/docs/page-not-found"]);
const DOCS_DEV_ROUTES = new Set(["/docs/dev/components", "/docs/dev-states/d14"]);
let docPages: { at: number; hrefs: Promise<Set<string> | null> } | undefined;

function knownDocPages(origin: string): Promise<Set<string> | null> {
  const now = Date.now();
  // Production: read once per instance. Dev: refresh every 5 s so new .mdx files show up.
  if (!docPages || (IS_DEV && now - docPages.at > 5000)) {
    const hrefs = fetch(new URL("/docs/search-index.json", origin))
      .then((r) => (r.ok ? (r.json() as Promise<{ kind: string; href: string }[]>) : Promise.reject(new Error(String(r.status)))))
      .then((records) => new Set(records.filter((r) => r.kind === "page").map((r) => r.href)))
      .catch(() => {
        docPages = undefined; // retry on the next request
        return null;
      });
    docPages = { at: now, hrefs };
  }
  return docPages.hrefs;
}

async function docsNotFound(request: NextRequest): Promise<NextResponse | undefined> {
  const path = request.nextUrl.pathname.replace(/\/$/, "");
  if (path !== "/docs" && !path.startsWith("/docs/")) return undefined;
  if (DOCS_ROUTES.has(path) || (IS_DEV && DOCS_DEV_ROUTES.has(path))) return undefined;
  const known = await knownDocPages(request.nextUrl.origin);
  if (!known || known.has(path)) return undefined;
  return NextResponse.rewrite(new URL("/docs/page-not-found", request.url), { status: 404 });
}

export async function proxy(request: NextRequest) {
  if (!SITE_ONLY || isOpen(request.nextUrl.pathname)) return (await docsNotFound(request)) ?? NextResponse.next();
  if (request.nextUrl.pathname.startsWith("/api/")) {
    return NextResponse.json({ error: { code: "not_found", message: "Not found." } }, { status: 404 });
  }
  return NextResponse.redirect(new URL("/", request.url), 307);
}

export const config = {
  // Skip framework files and static assets (fonts, brand SVGs, landing images and video, favicon).
  matcher: ["/((?!_next/|brand/|favicon|.*\\.(?:svg|png|jpe?g|webp|mp4|ico|woff2|txt|xml)$).*)"],
};
