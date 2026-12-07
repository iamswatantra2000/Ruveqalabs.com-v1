import Anthropic from "@anthropic-ai/sdk";

import { askContext } from "@/features/docs/ask/context";
import { CitationRewriter, NOT_COVERED, SYSTEM_PROMPT, validQuestion, type AskEvent } from "@/features/docs/ask/prompt";
import { allowQuestion, networkKey } from "@/features/docs/ask/rate-limit";

/** POST /api/docs/ask {question} → NDJSON stream of AskEvent lines (Figma D12).
 *
 *  Server only: ANTHROPIC_API_KEY never reaches the browser. Model from DOCS_ASK_MODEL
 *  (default claude-opus-5-5). The model sees only the visible docs pages ([!TODO] stripped),
 *  cached as one prompt block, and answers with [n] page citations or exactly NOT_COVERED.
 *
 *  Errors before the stream starts are JSON {error:{code,message}}:
 *  400 invalid_question · 429 rate_limited · 503 not_configured.
 *  Note: in production the waitlist-only proxy (src/proxy.ts) still returns 404 for this path
 *  until launch. */
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const MODEL = process.env.DOCS_ASK_MODEL || "claude-opus-5-5";

function error(status: number, code: string, message: string) {
  return Response.json({ error: { code, message } }, { status });
}

export async function POST(request: Request) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    body = undefined;
  }
  const question = validQuestion((body as { question?: unknown } | undefined)?.question);
  if (!question) return error(400, "invalid_question", "Ask a question of 1 to 500 characters.");

  if (!allowQuestion(networkKey(request))) {
    return error(429, "rate_limited", "You've asked a lot of questions. Try again in a few minutes, or use search.");
  }

  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) return error(503, "not_configured", "Ask the docs isn't switched on yet.");

  const { pages, corpus } = askContext();
  const encoder = new TextEncoder();
  // Nothing visible to answer from (production while every page is a draft): no model call.
  if (pages.length === 0) {
    const lines = [{ type: "not_covered" }, { type: "done" }].map((e) => JSON.stringify(e)).join("\n");
    return new Response(`${lines}\n`, { headers: { "content-type": "application/x-ndjson; charset=utf-8", "cache-control": "no-store" } });
  }
  const client = new Anthropic({ apiKey });

  const stream = new ReadableStream<Uint8Array>({
    async start(controller) {
      const send = (event: AskEvent) => controller.enqueue(encoder.encode(`${JSON.stringify(event)}\n`));
      const cites = new CitationRewriter(pages);
      // Hold the first characters back until we know whether the answer is NOT_COVERED.
      let head = "";
      let decided = false;
      let notCovered = false;

      const emit = (text: string) => {
        const out = cites.push(text);
        if (out) send({ type: "text", text: out });
      };

      try {
        const reply = client.beta.messages.stream(
          {
            model: MODEL,
            max_tokens: 16000,
            output_config: { effort: "medium" },
            // Refusal fallback: the API re-runs a declined request on its default fallback model.
            betas: ["server-side-fallback-2026-07-01"],
            fallbacks: "default",
            system: [
              { type: "text", text: SYSTEM_PROMPT },
              // The docs block is the large, stable prefix: cache it (refreshes on every hit).
              { type: "text", text: corpus, cache_control: { type: "ephemeral" } },
            ],
            messages: [{ role: "user", content: question }],
          },
          { signal: request.signal },
        );

        for await (const event of reply) {
          if (event.type !== "content_block_delta" || event.delta.type !== "text_delta") continue;
          if (decided) {
            if (!notCovered) emit(event.delta.text);
            continue;
          }
          head += event.delta.text;
          const trimmed = head.trimStart();
          if (trimmed.length < NOT_COVERED.length && NOT_COVERED.startsWith(trimmed)) continue;
          decided = true;
          notCovered = trimmed.startsWith(NOT_COVERED);
          if (!notCovered) emit(head);
        }

        const final = await reply.finalMessage();
        if (final.stop_reason === "refusal") {
          send({ type: "error", code: "refused" });
        } else if (notCovered || !decided || head.trim() === "" || head.trim().startsWith(NOT_COVERED)) {
          send({ type: "not_covered" });
        } else {
          const rest = cites.end();
          if (rest) send({ type: "text", text: rest });
          send({ type: "sources", sources: cites.sources() });
        }
        send({ type: "done" });
      } catch (err) {
        if (err instanceof Anthropic.APIError) {
          console.error(`[docs/ask] Claude API error ${err.status}: ${err.message}`);
        } else if (!request.signal.aborted) {
          console.error("[docs/ask] stream failed", err);
        }
        if (!request.signal.aborted) send({ type: "error", code: "upstream" });
      } finally {
        controller.close();
      }
    },
  });

  return new Response(stream, {
    headers: { "content-type": "application/x-ndjson; charset=utf-8", "cache-control": "no-store" },
  });
}
