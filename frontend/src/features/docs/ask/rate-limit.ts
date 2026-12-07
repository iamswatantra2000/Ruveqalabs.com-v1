import { createHash } from "node:crypto";

/** Per-network limit for Ask the docs: QUESTIONS per WINDOW_MS, keyed by a hash of the client IP
 *  (the IP itself is never kept). In memory, per server instance: on serverless (Vercel) each
 *  instance counts on its own and the count resets on a cold start, so this is a brake against
 *  casual abuse, not a hard cap. A shared store (Postgres, like the waitlist) makes it exact. */
export const QUESTIONS = 10;
export const WINDOW_MS = 10 * 60 * 1000;

const hits = new Map<string, number[]>();

export function networkKey(request: Request): string {
  const ip = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || request.headers.get("x-real-ip") || "unknown";
  return createHash("sha256").update(`ruveqalabs-ask:${ip}`).digest("hex");
}

/** Records one question; false when this network is over the limit. */
export function allowQuestion(key: string, now = Date.now()): boolean {
  const recent = (hits.get(key) ?? []).filter((t) => now - t < WINDOW_MS);
  if (recent.length >= QUESTIONS) {
    hits.set(key, recent);
    return false;
  }
  recent.push(now);
  hits.set(key, recent);
  // Keep the map small: drop networks with nothing in the window.
  if (hits.size > 5000) for (const [k, v] of hits) if (!v.some((t) => now - t < WINDOW_MS)) hits.delete(k);
  return true;
}
