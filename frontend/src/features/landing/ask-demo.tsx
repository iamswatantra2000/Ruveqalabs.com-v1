"use client";

import { ArrowRight, Search } from "lucide-react";
import { Spin } from "@/features/portal/loader";
import { useEffect, useRef, useState } from "react";

import { ASK_EXAMPLES, ASK_FALLBACK, type AskExample } from "./content";
import { AiChip, Citation } from "./parts";

type Phase = "idle" | "typing" | "thinking" | "answer";

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Ask the MES demo (Figma 32:400 Idle → Typing → Answer). Canned example data only:
 *  the question types at 30 ms/char, the answer streams at 30 ms/word, then the sources. */
export function AskDemo() {
  const [phase, setPhase] = useState<Phase>("idle");
  const [query, setQuery] = useState("");
  const [example, setExample] = useState<AskExample | null>(null);
  const [words, setWords] = useState(0);
  const timers = useRef<number[]>([]);

  const clear = () => {
    timers.current.forEach((t) => window.clearTimeout(t));
    timers.current = [];
  };
  useEffect(() => clear, []);

  const later = (fn: () => void, ms: number) => timers.current.push(window.setTimeout(fn, ms));

  const answer = (ex: AskExample) => {
    setExample(ex);
    const total = ex.answer.split(" ").length;
    if (reduced()) {
      setPhase("answer");
      setWords(total);
      return;
    }
    setPhase("thinking");
    setWords(0);
    later(() => {
      setPhase("answer");
      for (let i = 1; i <= total; i++) later(() => setWords(i), Math.min(30 * i, 1200 * (i / total)));
    }, 520);
  };

  const run = (ex: AskExample) => {
    clear();
    if (reduced()) {
      setQuery(ex.question);
      answer(ex);
      return;
    }
    setPhase("typing");
    setExample(null);
    setQuery("");
    [...ex.question].forEach((_, i) => later(() => setQuery(ex.question.slice(0, i + 1)), 30 * (i + 1)));
    later(() => answer(ex), 30 * ex.question.length + 240);
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = query.trim();
    if (!q) return;
    clear();
    answer(ASK_EXAMPLES.find((x) => x.question.toLowerCase() === q.toLowerCase()) ?? { ...ASK_FALLBACK, question: q });
  };

  const shown = example ? example.answer.split(" ").slice(0, words) : [];

  return (
    <div className="lp-glass-solid flex flex-col gap-3.5 rounded-[20px] p-4 sm:p-5">
      <form onSubmit={submit} className="flex items-center gap-2.5 rounded-[14px] border border-default bg-canvas py-1.5 pr-1.5 pl-4 focus-within:border-strong">
        <Search aria-hidden size={16} className="shrink-0 text-fg-muted" />
        <label htmlFor="lp-ask" className="sr-only">Ask the MES</label>
        <input
          id="lp-ask"
          value={query}
          onChange={(e) => {
            clear();
            setPhase("idle");
            setQuery(e.target.value);
          }}
          placeholder="Ask the MES anything…"
          autoComplete="off"
          className="min-w-0 flex-1 bg-transparent text-body text-fg-primary outline-none placeholder:text-fg-muted"
        />
        {phase === "typing" && <span aria-hidden className="lp-caret -ml-2" />}
        <button
          type="submit"
          className="lp-send grid size-9 shrink-0 place-items-center rounded-[10px] transition-transform hover:scale-105"
        >
          <ArrowRight aria-hidden size={16} strokeWidth={2.25} />
          <span className="sr-only">Ask</span>
        </button>
      </form>

      <div className="flex flex-wrap gap-1.5">
        {ASK_EXAMPLES.map((ex) => (
          <button
            key={ex.question}
            type="button"
            onClick={() => run(ex)}
            aria-pressed={example?.question === ex.question}
            className="h-[30px] rounded-full border border-strong bg-default px-2.5 text-caption text-fg-secondary transition-colors hover:text-fg-primary aria-pressed:border-accent-bg aria-pressed:text-fg-primary"
          >
            {ex.question}
          </button>
        ))}
      </div>

      <div aria-live="polite" aria-busy={phase === "thinking" || (phase === "answer" && example !== null && words < example.answer.split(" ").length)}>
        {phase === "thinking" && (
          <p className="flex items-center gap-2 px-1 text-caption text-fg-muted">
            <span className="text-ai-solid"><Spin /></span> Reading MES records…
          </p>
        )}
        {phase === "answer" && example && (
          <div className="lp-ai-block lp-panel flex flex-col gap-2.5 rounded-card px-4 py-3.5">
            <div className="flex items-center justify-between gap-2">
              <AiChip>AI answer</AiChip>
              <span className="font-mono text-[11px] text-fg-muted">Example data</span>
            </div>
            <p className="text-body text-fg-primary">
              {shown.map((w, i) => (
                <span key={i} className="lp-word">{w} </span>
              ))}
            </p>
            {words >= example.answer.split(" ").length && (
              <div className="lp-panel flex flex-wrap gap-1.5">
                {example.sources.map((s) => (
                  <Citation key={s}>{s}</Citation>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
