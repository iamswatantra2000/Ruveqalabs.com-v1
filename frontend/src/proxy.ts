import { NextResponse, type NextRequest } from "next/server";

/** Waitlist-only mode: while Ruveqalabs is in private beta, visitors see only the waitlist at "/".
 *  Every other page sends them there. The waitlist API (/api/waitlist) keeps working.
 *
 *  On by default in production builds, off in `next dev` so the app can still be built.
 *  Override with WAITLIST_ONLY=1 or WAITLIST_ONLY=0. */
const WAITLIST_ONLY =
  (process.env.WAITLIST_ONLY ?? (process.env.NODE_ENV === "production" ? "1" : "0")) === "1";

const OPEN = new Set(["/", "/api/waitlist"]);

export function proxy(request: NextRequest) {
  if (!WAITLIST_ONLY || OPEN.has(request.nextUrl.pathname)) return NextResponse.next();
  if (request.nextUrl.pathname.startsWith("/api/")) {
    return NextResponse.json({ error: { code: "not_found", message: "Not found." } }, { status: 404 });
  }
  return NextResponse.redirect(new URL("/", request.url), 307);
}

export const config = {
  // Skip framework files and static assets (fonts, brand SVGs, favicon).
  matcher: ["/((?!_next/|brand/|favicon|.*\\.(?:svg|png|ico|woff2|txt|xml)$).*)"],
};
