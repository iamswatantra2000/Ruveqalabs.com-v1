/** Site-only mode: while Ruveqalabs is in private beta, visitors see the landing page at "/"
 *  and the public docs; the app stays closed. On by default in production builds, off in
 *  `next dev`. Override with SITE_ONLY=1 or SITE_ONLY=0 (the old WAITLIST_ONLY still works). */
export const SITE_ONLY =
  (process.env.SITE_ONLY ?? process.env.WAITLIST_ONLY ?? (process.env.NODE_ENV === "production" ? "1" : "0")) === "1";
