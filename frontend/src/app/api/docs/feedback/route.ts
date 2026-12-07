import { createHash } from "node:crypto";

import { neon, type NeonQueryFunction } from "@neondatabase/serverless";

/** POST /api/docs/feedback — "Was this page helpful?" from the docs (Feedback, D03–D10).
 *
 *  Body: { path: "/docs/...", helpful: boolean, comment?: string (≤ 1000 chars) }.
 *  With DATABASE_URL set (Vercel's Neon integration), the answer is saved to `docs_feedback`,
 *  created on first use, same pattern as /api/waitlist. No personal data: no account, no email,
 *  no IP. The network is kept only as a salted hash, for one hour, for the rate limit.
 *  Without DATABASE_URL (local dev) it answers 503 not_configured and the browser keeps the
 *  answer in localStorage as before. */

const PER_HOUR = 30;
const MAX_COMMENT = 1000;
const PATH = /^\/docs(\/[a-z0-9][a-z0-9-]*){0,3}$/;

function error(status: number, code: string, message: string) {
  return Response.json({ error: { code, message } }, { status });
}

// Tables are created on first use (idempotent), once per server instance.
let ready: Promise<unknown> | undefined;
function ensureSchema(sql: NeonQueryFunction<false, false>) {
  ready ??= sql.transaction([
    sql`CREATE TABLE IF NOT EXISTS docs_feedback (
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
          page_path text NOT NULL CHECK (char_length(page_path) <= 200),
          helpful boolean NOT NULL,
          comment text CHECK (comment IS NULL OR char_length(comment) <= 1000),
          created_at timestamptz NOT NULL DEFAULT now())`,
    sql`CREATE TABLE IF NOT EXISTS docs_feedback_rate (
          ip_hash text NOT NULL,
          hour timestamptz NOT NULL,
          hits int NOT NULL DEFAULT 0,
          PRIMARY KEY (ip_hash, hour))`,
  ]);
  return ready.catch((e: unknown) => {
    ready = undefined; // retry on the next request
    throw e;
  });
}

export async function POST(request: Request): Promise<Response> {
  const url = process.env.DATABASE_URL;
  if (!url) return error(503, "not_configured", "Feedback storage isn't set up here; it stays in this browser.");

  const body = (await request.json().catch(() => null)) as { path?: unknown; helpful?: unknown; comment?: unknown } | null;
  const path = typeof body?.path === "string" ? body.path : "";
  if (path.length > 200 || !PATH.test(path)) return error(422, "invalid_path", "Unknown docs page.");
  if (typeof body?.helpful !== "boolean") return error(422, "invalid_helpful", "Answer yes or no.");
  const helpful = body.helpful;
  const raw = typeof body?.comment === "string" ? body.comment.trim() : "";
  if (raw.length > MAX_COMMENT) return error(422, "comment_too_long", `Keep the comment under ${MAX_COMMENT} characters.`);
  const comment = raw || null;

  try {
    const sql = neon(url);
    await ensureSchema(sql);

    const ip = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || "unknown";
    const ipHash = createHash("sha256").update(`ruveqalabs-docs-feedback:${ip}`).digest("hex");
    const [rate] = (await sql`
      WITH bump AS (
        INSERT INTO docs_feedback_rate (ip_hash, hour, hits) VALUES (${ipHash}, date_trunc('hour', now()), 1)
        ON CONFLICT (ip_hash, hour) DO UPDATE SET hits = docs_feedback_rate.hits + 1
        RETURNING hits
      ), sweep AS (
        DELETE FROM docs_feedback_rate WHERE hour < date_trunc('hour', now()) - interval '1 hour'
      )
      SELECT hits FROM bump`) as { hits: number }[];
    if ((rate?.hits ?? 0) > PER_HOUR) {
      return error(429, "too_many_requests", "Too much feedback from this network. Try again in an hour.");
    }

    await sql`INSERT INTO docs_feedback (page_path, helpful, comment) VALUES (${path}, ${helpful}, ${comment})`;
    return Response.json({ saved: true }, { status: 201 });
  } catch {
    return error(500, "internal_error", "Something went wrong on our side.");
  }
}
