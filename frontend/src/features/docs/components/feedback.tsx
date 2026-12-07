"use client";

import { CircleCheck, ThumbsDown, ThumbsUp } from "lucide-react";
import { useId, useState } from "react";

import { buttonClass } from "./button-styles";
import { saveFeedback, useFeedback } from "./progress-bridge";
import { useHydrated } from "./use-hydrated";

/** Docs/Feedback (75:580). "Was this page helpful?" Yes / No; No opens an optional comment with
 *  Skip and Send. Answers are kept in this browser through the progress interface; the
 *  store also POSTs it; the thanks line follows `delivered` (R7). The page shell renders this; the MDX
 *  `<Feedback />` tag is a no-op (mdx-map) so it never appears twice. Same props as the
 *  shell's interim copy so `shell/parts.ts` can switch in one line. Needs JS: hidden before
 *  hydration rather than showing buttons that do nothing. */
export function Feedback({ href, prompt = "Was this page helpful?", forceSent }: { href: string; prompt?: string; forceSent?: boolean }) {
  const hydrated = useHydrated();
  const saved = useFeedback(href);
  const [picked, setPicked] = useState<"yes" | "no" | null>(null);
  const [comment, setComment] = useState("");
  const id = useId();

  if (!hydrated) return null;
  const state = forceSent || saved?.sent ? "sent" : picked === "no" ? "comment" : "ask";
  // R7: copy follows where the answer ended up; plain thanks while the POST is in flight.
  const thanks =
    saved?.delivered === "server"
      ? "Thanks. The docs team reads every comment."
      : saved?.delivered === "browser"
        ? "Thanks. Saved in this browser."
        : "Thanks for telling us.";
  const choice = (on: boolean) =>
    `inline-flex min-h-docs-target items-center gap-2 rounded-button border px-3 py-2 type-docs-small transition-colors duration-fast ${
      on ? "border-accent-bg bg-accent-subtle text-fg-primary" : "border-default text-fg-secondary hover:border-strong hover:text-fg-primary"
    }`;

  return (
    <section aria-label="Feedback" className="flex max-w-docs-content flex-col gap-4 border-t border-subtle pt-6">
      <div role="status" aria-live="polite" className="empty:absolute">
        {state === "sent" ? (
          <p className="!m-0 flex items-center gap-2 type-docs-small text-fg-secondary">
            <CircleCheck aria-hidden size={16} strokeWidth={1.5} className="text-success-fg" />
            {thanks}
          </p>
        ) : null}
      </div>
      {state !== "sent" ? (
        <div className="flex flex-wrap items-center gap-4">
          <p className="!m-0 type-docs-small text-fg-primary">{prompt}</p>
          <div className="flex gap-2">
            <button type="button" className={choice(false)} onClick={() => saveFeedback(href, { answer: "yes", sent: true })}>
              <ThumbsUp aria-hidden size={14} strokeWidth={1.5} /> Yes
            </button>
            <button type="button" aria-pressed={picked === "no"} className={choice(picked === "no")} onClick={() => setPicked("no")}>
              <ThumbsDown aria-hidden size={14} strokeWidth={1.5} /> No
            </button>
          </div>
        </div>
      ) : null}
      {state === "comment" ? (
        <form
          className="flex flex-col gap-2 starting:translate-y-1 starting:opacity-0 transition duration-base ease-docs-out"
          onSubmit={(e) => {
            e.preventDefault();
            saveFeedback(href, { answer: "no", comment: comment.trim() || undefined, sent: true });
          }}
        >
          <label htmlFor={id} className="type-docs-small-strong text-fg-primary">
            What were you looking for?
          </label>
          <textarea
            id={id}
            autoFocus
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="For example: how to set the start point when the die change time is unknown"
            aria-describedby={`${id}-note`}
            className="h-24 w-full resize-y rounded-input border border-control bg-canvas px-3 py-2 type-docs-small text-fg-primary placeholder:text-fg-muted"
          />
          <p id={`${id}-note`} className="!m-0 type-docs-caption text-fg-muted">
            Optional. Please don&apos;t include personal data.
          </p>
          <div className="mt-1 flex gap-2">
            <button type="button" className={buttonClass("ghost")} onClick={() => saveFeedback(href, { answer: "no", sent: true })}>
              Skip
            </button>
            <button type="submit" className={buttonClass("primary")}>
              Send
            </button>
          </div>
        </form>
      ) : null}
    </section>
  );
}
