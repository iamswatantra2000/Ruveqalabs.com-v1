"use client";

import { useEffect, useState } from "react";

import type { AskEvent, Source } from "./prompt";

export type LiveStatus =
  | "thinking" // sent, nothing back yet ("Reading the docs…")
  | "streaming"
  | "answered"
  | "not-covered"
  | "error"
  | "rate-limited"
  | "not-configured";

export type LiveAnswer = { status: LiveStatus; text: string; sources: Source[] };

const THINKING: LiveAnswer = { status: "thinking", text: "", sources: [] };

/** Asks POST /api/docs/ask and follows its NDJSON stream. Mount it with key={question};
 *  `retry` asks the same question again. */
export function useAsk(question: string): LiveAnswer & { retry: () => void } {
  const [state, setState] = useState<LiveAnswer>(THINKING);
  const [attempt, setAttempt] = useState(0);
  const retry = () => {
    setState(THINKING);
    setAttempt((a) => a + 1);
  };

  useEffect(() => {
    if (!question) return;
    const abort = new AbortController();
    let text = "";

    (async () => {
      const res = await fetch("/api/docs/ask", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ question }),
        signal: abort.signal,
      });
      if (!res.ok || !res.body) {
        const code = ((await res.json().catch(() => null)) as { error?: { code?: string } } | null)?.error?.code;
        const status: LiveStatus =
          code === "rate_limited" ? "rate-limited" : code === "not_configured" ? "not-configured" : "error";
        setState({ status, text: "", sources: [] });
        return;
      }
      const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      let finished = false;
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += value;
        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";
        for (const line of lines) {
          if (!line.trim()) continue;
          const event = JSON.parse(line) as AskEvent;
          if (event.type === "text") {
            text += event.text;
            setState({ status: "streaming", text, sources: [] });
          } else if (event.type === "sources") {
            setState({ status: "answered", text, sources: event.sources });
            finished = true;
          } else if (event.type === "not_covered") {
            setState({ status: "not-covered", text: "", sources: [] });
            finished = true;
          } else if (event.type === "error") {
            setState({ status: "error", text: "", sources: [] });
            finished = true;
          }
        }
      }
      if (!finished) setState({ status: "error", text: "", sources: [] });
    })().catch(() => {
      if (!abort.signal.aborted) setState({ status: "error", text: "", sources: [] });
    });

    return () => abort.abort();
  }, [question, attempt]);

  return { ...state, retry };
}

/** Reveals text at about 30 ms per word, catching up with what has arrived; reduced motion
 *  shows it at once (motion-spec: duration-stream, whole block capped at 1.2 s). */
export function useRevealed(text: string): string {
  const [n, setN] = useState(0);
  const words = text.split(" ");
  const total = words.length;
  useEffect(() => {
    if (n >= total) return;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    // Behind by a lot (fast stream): take bigger steps so the reader is never > 1.2 s behind.
    const step = reduced ? total - n : Math.max(1, Math.ceil((total - n) / 40));
    const t = setTimeout(() => setN((c) => Math.min(total, c + step)), reduced ? 0 : 30);
    return () => clearTimeout(t);
  }, [n, total]);
  return words.slice(0, n).join(" ");
}
