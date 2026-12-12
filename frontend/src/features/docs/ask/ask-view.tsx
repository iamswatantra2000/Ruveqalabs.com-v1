"use client";

import { ArrowLeft, ArrowRight, FileSearch, Link as LinkIcon, Sparkles, ThumbsDown, ThumbsUp, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import type { SearchRecord } from "@/features/docs/content/search-index";
import { saveFeedback, useProgress } from "@/features/docs/progress/store";
import { search } from "@/features/docs/search/search-engine";
import { useDocsSearch } from "@/features/docs/search/search-provider";

import type { Source } from "./prompt";
import { useAsk, useRevealed } from "./use-ask";

/** D12 Ask the docs (Figma 88:8764 answered · 88:8961 streaming · 88:9120 not covered ·
 *  96:12188 error). A real question goes to POST /api/docs/ask (Claude, answers only from the
 *  docs, [n] citations, streamed). Without ANTHROPIC_API_KEY on the server the route answers
 *  503 not_configured and this view says honestly that Ask isn't switched on yet, with the
 *  closest pages from search. The designed states stay reachable with `?state=` for review,
 *  labelled as a sample. Iris = AI only; no persona name. */

export type AskState = "streaming" | "answered" | "not-covered" | "error" | "rate-limited";

const SAMPLE_Q = "Which brackets do I need to contain after the ST20 die change?";
const SAMPLE_ANSWER = [
  "Contain every bracket in the suspect range: from the first part pressed on ST20 after the die change (the start point) to the last part made before the fix or line stop (the stop point) [1][2].",
  "To find that range, trace backward from the cracked parts to what they share, then trace forward from that common factor, \"ST20, after the die change\", to every part it touched and where those parts are now [1].",
  "Containment is D3 in the 8D method. Hold the parts in the range, including ones that are not cracked yet, and record where each one is: in stock, in transit or at the customer [3].",
];
type SourceCard = Source & { path?: string };
const SAMPLE_SOURCES: SourceCard[] = [
  { n: 1, title: "Genealogy and traceability", path: "MES intelligence · Start and stop points", href: "/docs/mes/genealogy-and-traceability#start-and-stop-points" },
  { n: 2, title: "Suspect range", path: "Ruveqalabs docs · Glossary", href: "/docs/product/glossary#suspect-range" },
  { n: 3, title: "The 8D method, D0 to D8", path: "Quality intelligence · The eight disciplines", href: "/docs/quality/8d-method#the-eight-disciplines" },
];

const PRIMARY =
  "flex h-control-lg shrink-0 items-center justify-center rounded-button bg-accent-bg px-5 type-docs-button text-fg-on-accent transition-colors duration-fast hover:bg-accent-hover disabled:opacity-45";
const SECONDARY =
  "flex h-control-lg items-center justify-center rounded-button border border-strong bg-raised px-5 type-docs-button text-fg-primary transition-colors duration-fast hover:bg-surface";

function useIndex(): SearchRecord[] | null {
  const [records, setRecords] = useState<SearchRecord[] | null>(null);
  useEffect(() => {
    let live = true;
    fetch("/docs/search-index.json")
      .then((r) => (r.ok ? (r.json() as Promise<SearchRecord[]>) : []))
      .then((r) => live && setRecords(r))
      .catch(() => live && setRecords([]));
    return () => {
      live = false;
    };
  }, []);
  return records;
}

/** Words appear at 30 ms each, the whole block within 1.2 s; reduced motion shows it at once. */
function useStream(text: string, run: boolean): string {
  const words = useMemo(() => text.split(" "), [text]);
  const [n, setN] = useState(run ? 0 : words.length);
  useEffect(() => {
    if (!run) return;
    // Reduced motion: the whole answer lands on the first tick.
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const step = reduced ? words.length : Math.max(1, Math.ceil(words.length / 40));
    const t = setInterval(() => setN((c) => (c >= words.length ? c : c + step)), 30);
    return () => clearInterval(t);
  }, [run, words]);
  return words.slice(0, n).join(" ");
}

function Cites({ text }: { text: string }) {
  const parts = text.split(/(\[\d+\])/g);
  return (
    <>
      {parts.map((p, i) =>
        /^\[\d+\]$/.test(p) ? (
          <a key={i} href={`#source-${p.slice(1, -1)}`} className="font-semibold text-ai-fg">
            {p}
          </a>
        ) : (
          p
        ),
      )}
    </>
  );
}

function SampleAnswer({ streaming }: { streaming: boolean }) {
  const full = SAMPLE_ANSWER.join("\n\n");
  const shown = useStream(full, streaming);
  return <AnswerCard shown={shown} done={shown.length >= full.length} sources={SAMPLE_SOURCES} />;
}

function AnswerCard({ shown, done: doneStreaming, sources }: { shown: string; done: boolean; sources: SourceCard[] }) {
  return (
    <section aria-label="Answer" aria-busy={!doneStreaming} className="flex flex-col gap-4 rounded-card border border-ai-border bg-surface px-6 py-6">
      <p className="flex items-center gap-2 type-label text-ai-fg">
        <Sparkles aria-hidden size={16} strokeWidth={1.5} /> AI
      </p>
      <div className="flex flex-col gap-4 type-docs-body text-fg-primary">
        {shown.split("\n\n").map((para, i) => (
          <p key={i}>
            <Cites text={para} />
          </p>
        ))}
      </div>
      {doneStreaming ? (
        <>
          <p className="type-docs-small text-fg-secondary">Sources</p>
          <ul className="flex flex-col gap-2">
            {sources.map((s) => (
              <li key={s.n} id={`source-${s.n}`}>
                <Link href={s.href} className="flex items-center gap-4 rounded-card border border-subtle bg-raised px-4 py-3 transition-colors duration-fast hover:border-default">
                  <span className="flex size-6 items-center justify-center rounded-input border border-ai-border bg-ai-bg type-docs-caption text-ai-fg">{s.n}</span>
                  <span className="flex flex-1 flex-col">
                    <span className="type-docs-h4 text-fg-primary">{s.title}</span>
                    <span className="type-docs-caption text-fg-secondary">{s.path ?? s.href.replace(/^\/docs\//, "").replace(/#.*$/, "")}</span>
                  </span>
                  <ArrowRight aria-hidden size={16} strokeWidth={1.5} className="text-fg-secondary" />
                </Link>
              </li>
            ))}
          </ul>
          <div className="flex items-center gap-3">
            <span className="type-docs-small text-fg-secondary">Did this answer help?</span>
            <button type="button" aria-label="Yes, it helped" className="flex size-8 items-center justify-center rounded-button border border-default text-fg-secondary hover:text-fg-primary">
              <ThumbsUp aria-hidden size={16} strokeWidth={1.5} />
            </button>
            <button type="button" aria-label="No, it didn't help" className="flex size-8 items-center justify-center rounded-button border border-default text-fg-secondary hover:text-fg-primary">
              <ThumbsDown aria-hidden size={16} strokeWidth={1.5} />
            </button>
            <span className="ml-auto flex items-center gap-2 type-docs-small text-fg-secondary">
              <LinkIcon aria-hidden size={16} strokeWidth={1.5} /> Copy answer with sources
            </span>
          </div>
        </>
      ) : (
        <p className="type-docs-caption text-fg-muted" role="status">
          Writing the answer…
        </p>
      )}
    </section>
  );
}

function ClosestPages({ question, records }: { question: string; records: SearchRecord[] | null }) {
  const hits = useMemo(() => (records ? search(records, question).flatMap((g) => g.hits) : []), [records, question]);
  // A question is many words; also try each longer word on its own so something close shows.
  const loose = useMemo(() => {
    if (!records || hits.length) return hits;
    const seen = new Set<string>();
    return question
      .split(/\s+/)
      .filter((w) => w.length > 3)
      .flatMap((w) => search(records, w).flatMap((g) => g.hits))
      .filter((h) => (seen.has(h.href) ? false : (seen.add(h.href), true)))
      .slice(0, 4);
  }, [records, hits, question]);
  if (records === null) return <p className="type-docs-caption text-fg-muted">Looking for the closest pages…</p>;
  if (loose.length === 0) return <p className="type-docs-small text-fg-secondary">No page comes close yet.</p>;
  return (
    <ul className="flex flex-col gap-2">
      {loose.slice(0, 4).map((h) => (
        <li key={h.id}>
          <Link href={h.href} className="flex items-center gap-3 rounded-card border border-subtle bg-raised px-4 py-3 transition-colors duration-fast hover:border-default">
            <FileSearch aria-hidden size={16} strokeWidth={1.5} className="text-fg-muted" />
            <span className="flex min-w-0 flex-1 flex-col">
              <span className="truncate type-docs-small text-fg-primary">{h.title}</span>
              <span className="truncate type-docs-caption text-fg-muted">{h.snippetView}</span>
            </span>
            <ArrowRight aria-hidden size={16} strokeWidth={1.5} className="text-fg-secondary" />
          </Link>
        </li>
      ))}
    </ul>
  );
}

function TellUs({ question }: { question: string }) {
  const key = `ask:${question}`;
  const saved = useProgress().feedback[key];
  const [text, setText] = useState("");
  if (saved?.sent) {
    return (
      <p role="status" className="type-docs-small text-fg-secondary">
        Thanks. Noted in this browser; sending requests to the docs team comes with sign-in.
      </p>
    );
  }
  return (
    <form
      className="flex flex-col gap-2"
      onSubmit={(e) => {
        e.preventDefault();
        saveFeedback(key, { answer: "no", comment: text, sent: true });
      }}
    >
      <label htmlFor="ask-tell-us" className="type-docs-small-strong text-fg-primary">
        Tell us what you needed
      </label>
      <textarea
        id="ask-tell-us"
        rows={2}
        value={text}
        onChange={(e) => setText(e.target.value)}
        className="w-full rounded-input border border-control bg-sunken px-3 py-2 type-docs-small text-fg-primary"
      />
      <button type="submit" className={`${SECONDARY} self-start`}>
        Send
      </button>
    </form>
  );
}

type Panel = AskState | "thinking" | "not-configured";

/** A real question: POST /api/docs/ask, streamed. */
function LiveAnswer({ question, records }: { question: string; records: SearchRecord[] | null }) {
  const live = useAsk(question);
  const shown = useRevealed(live.text);
  if (live.status === "streaming" || live.status === "answered") {
    const done = live.status === "answered" && shown.length >= live.text.length;
    return <AnswerCard shown={shown} done={done} sources={live.sources} />;
  }
  return <AskPanels status={live.status} question={question} records={records} onRetry={live.retry} />;
}

/** Every non-answer state, shared by the live flow and the `?state=` samples. */
function AskPanels({
  status,
  question,
  records,
  onRetry,
}: {
  status: Panel;
  question: string;
  records: SearchRecord[] | null;
  onRetry: () => void;
}) {
  const { openSearch } = useDocsSearch();
  if (status === "answered" || status === "streaming") return <SampleAnswer streaming={status === "streaming"} />;

  if (status === "thinking") {
    return (
      <section aria-busy className="flex flex-col gap-3 rounded-card border border-ai-border bg-surface px-6 py-6">
        <p className="flex items-center gap-2 type-label text-ai-fg">
          <Sparkles aria-hidden size={16} strokeWidth={1.5} /> AI
        </p>
        <p role="status" className="type-docs-small text-fg-secondary">
          Reading the docs…
        </p>
      </section>
    );
  }

  if (status === "error") {
    return (
      <section className="flex flex-col items-start gap-3 rounded-card border border-default bg-surface px-6 py-5">
        <p className="flex items-center gap-2 type-docs-h4 text-fg-primary">
          <TriangleAlert aria-hidden size={16} strokeWidth={1.5} className="text-warning-fg" /> Couldn&apos;t get an answer
        </p>
        <p className="type-docs-small text-fg-secondary">Try again, or use the search results: they are one keystroke away.</p>
        <div className="flex gap-3">
          <button type="button" className={PRIMARY} onClick={onRetry}>
            Try again
          </button>
          <button type="button" className={SECONDARY} onClick={() => openSearch(question)}>
            Back to results
          </button>
        </div>
      </section>
    );
  }

  if (status === "rate-limited") {
    return (
      <section className="flex flex-col items-start gap-3 rounded-card border border-default bg-surface px-6 py-5">
        <p className="type-docs-h4 text-fg-primary">You&apos;ve asked a lot of questions</p>
        <p className="type-docs-small text-fg-secondary">Try again in a few minutes. Sign in for more, or use search.</p>
        <div className="flex gap-3">
          <Link href="/sign-in" className={PRIMARY}>
            Sign in
          </Link>
          <button type="button" className={SECONDARY} onClick={() => openSearch(question)}>
            Search the docs
          </button>
        </div>
      </section>
    );
  }

  // not-covered, or not-configured (no API key on the server): never an invented answer.
  return (
    <section className="flex flex-col gap-4 rounded-card border border-ai-border bg-surface px-6 py-6">
      <p className="flex items-center gap-2 type-label text-ai-fg">
        <Sparkles aria-hidden size={16} strokeWidth={1.5} /> AI
      </p>
      {status === "not-covered" ? (
        <>
          <h2 className="type-docs-h4 text-fg-primary">The docs don&apos;t cover this yet</h2>
          <p className="type-docs-small text-fg-secondary">Nothing in the published docs answers this, so there is no answer rather than a guess. These pages come closest:</p>
        </>
      ) : (
        <>
          <h2 className="type-docs-h4 text-fg-primary">Ask the docs isn&apos;t switched on yet</h2>
          <p className="type-docs-small text-fg-secondary">
            It will answer from the published docs, with sources. Until then, these pages come closest to your question:
          </p>
        </>
      )}
      <ClosestPages question={question} records={records} />
      <TellUs question={question} />
    </section>
  );
}

export function AskView({ initialQuestion, state }: { initialQuestion: string; state?: AskState }) {
  const router = useRouter();
  const { openSearch } = useDocsSearch();
  const records = useIndex();
  const [draft, setDraft] = useState("");
  const question = state ? SAMPLE_Q : initialQuestion;

  const ask = (q: string) => {
    const t = q.trim();
    if (!t) return;
    setDraft("");
    router.push(`/docs/ask?q=${encodeURIComponent(t)}`);
  };

  return (
    <div className="flex w-docs-content flex-col gap-6 [[data-density=floor]_&]:w-full">
      <div className="flex flex-col items-start gap-3">
        <button type="button" onClick={() => openSearch(question)} className="flex items-center gap-2 type-docs-small text-fg-secondary hover:text-fg-primary">
          <ArrowLeft aria-hidden size={16} strokeWidth={1.5} /> Back to results
        </button>
        <span className="flex items-center gap-2 rounded-full border border-ai-border bg-ai-bg px-3 py-1 type-docs-caption text-ai-fg">
          <Sparkles aria-hidden size={14} strokeWidth={1.5} /> AI · answers from the published docs only
        </span>
        <h1 className="type-docs-h1 text-fg-primary">Ask the docs</h1>
        <p className="type-docs-small text-fg-secondary">Answers come only from the published docs, with numbered sources. It does not see your plant data.</p>
      </div>

      {state ? (
        <p className="rounded-input border border-dashed border-strong px-3 py-2 type-docs-caption text-fg-muted">
          Sample · design review of the “{state}” state. This is not a real answer.
        </p>
      ) : null}

      {question ? (
        <div className="flex flex-col gap-1 rounded-card bg-surface px-4 py-3">
          <span className="type-docs-caption text-fg-secondary">You asked</span>
          <span className="type-docs-body text-fg-primary">{question}</span>
        </div>
      ) : null}

      {state ? (
        <AskPanels status={state} question={question} records={records} onRetry={() => router.refresh()} />
      ) : question ? (
        <LiveAnswer key={question} question={question} records={records} />
      ) : null}

      <form
        className="flex items-center gap-2 rounded-card border border-default bg-surface p-2 pl-4"
        onSubmit={(e) => {
          e.preventDefault();
          ask(draft);
        }}
      >
        <label htmlFor="ask-input" className="sr-only">
          {question ? "Ask a follow-up question" : "Ask a question"}
        </label>
        <input
          id="ask-input"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder={question ? "Ask a follow-up question" : "Ask a question about Ruveqalabs, quality or MES"}
          className="min-w-0 flex-1 bg-transparent type-docs-body text-fg-primary outline-none placeholder:text-fg-muted"
        />
        <button type="submit" className={PRIMARY} disabled={!draft.trim()}>
          Ask
        </button>
      </form>
      <p className="type-docs-caption text-fg-muted">AI answers can be wrong. Check the cited page before you act on an answer.</p>
    </div>
  );
}
