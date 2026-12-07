"use client";

import { ArrowRight, CircleCheck, CircleX, RotateCcw } from "lucide-react";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";

import { buttonClass } from "../button-styles";
import { Callout } from "../callout";
import { formatDate } from "../format-date";
import { Keycap } from "../keycap";
import { markComplete, saveQuizResult, useQuizResult } from "../progress-bridge";
import { ProgressBar } from "../progress-bar";
import { useHydrated } from "../use-hydrated";

export type QuizQuestion = { prompt: string; why?: string; options: { label: ReactNode; correct: boolean }[] };

/** Docs/Quiz card (Figma 71:1368) + Docs/Quiz option (71:1202).
 *  One question at a time: pick (radio group, keys 1–n), Check, then Correct / Not quite with icon
 *  + word + why. Wrong answers retry. The first try of each question counts for the score; the
 *  end screen shows it, "You passed" at ≥ 80 %, saves it via the progress interface and offers
 *  the next lesson ("Continue anyway" below 80 %). Without JS: every question with its options
 *  and a "Show answer" disclosure. Motion: colours fast; result reveal base; no shake. */
const PASS = 0.8;

type Phase = "answering" | "checked" | "end";

function nextHref(): string | undefined {
  return document.querySelector<HTMLAnchorElement>("[data-docs-next] a[href]")?.getAttribute("href") ?? undefined;
}

export function QuizCard({ id, questions }: { id: string; questions: QuizQuestion[] }) {
  const hydrated = useHydrated();
  const pathname = usePathname();
  const router = useRouter();
  const groupName = useId();
  const saved = useQuizResult(id);

  const [index, setIndex] = useState(0);
  const [choice, setChoice] = useState<number | null>(null);
  const [phase, setPhase] = useState<Phase>("answering");
  const [firstTry, setFirstTry] = useState<(boolean | undefined)[]>([]);
  const resultRef = useRef<HTMLDivElement>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const optionsRef = useRef<HTMLDivElement>(null);
  const [focusTarget, setFocusTarget] = useState<"result" | "end" | "options" | null>(null);

  // Move focus to what just changed (Figma: "Focus moves to the result").
  useEffect(() => {
    if (focusTarget === "result") resultRef.current?.focus();
    if (focusTarget === "end") endRef.current?.focus();
    if (focusTarget === "options") optionsRef.current?.querySelector<HTMLInputElement>("input")?.focus();
  }, [focusTarget, index, phase]);

  const total = questions.length;
  const q = questions[index];

  if (!hydrated || !q) {
    return (
      <section aria-label="Check yourself" className="flex max-w-docs-content flex-col gap-5 rounded-card border border-subtle bg-surface p-6">
        <p className="type-label text-fg-muted">Check yourself</p>
        <ol className="flex list-decimal flex-col gap-5 pl-5">
          {questions.map((qq, qi) => (
            <li key={qi} className="type-docs-h4 text-fg-primary">
              <p>{qq.prompt}</p>
              <ul className="mt-2 flex list-disc flex-col gap-1 pl-5 type-docs-small text-fg-secondary">
                {qq.options.map((o, oi) => (
                  <li key={oi}>{o.label}</li>
                ))}
              </ul>
              <details className="mt-2 type-docs-small text-fg-secondary">
                <summary className="cursor-pointer text-accent-fg">Show answer</summary>
                <p className="mt-1">
                  <strong className="text-fg-primary">{qq.options.find((o) => o.correct)?.label}</strong>
                  {qq.why ? <> · {qq.why}</> : null}
                </p>
              </details>
            </li>
          ))}
        </ol>
      </section>
    );
  }

  const chosen = choice === null ? undefined : q.options[choice];
  const isRight = Boolean(chosen?.correct);
  const score = firstTry.filter(Boolean).length;
  const passed = score >= Math.ceil(total * PASS);
  const isLast = index === total - 1;

  const check = () => {
    if (choice === null) return;
    setFirstTry((ft) => {
      if (ft[index] !== undefined) return ft;
      const next = [...ft];
      next[index] = isRight;
      return next;
    });
    setPhase("checked");
    setFocusTarget("result");
  };

  const finish = (finalScore: number) => {
    const didPass = finalScore >= Math.ceil(total * PASS);
    saveQuizResult(id, {
      score: finalScore,
      total,
      passedOn: didPass ? new Date().toISOString().slice(0, 10) : undefined,
    });
    if (didPass && pathname) markComplete(pathname);
    setPhase("end");
    setFocusTarget("end");
  };

  const advance = () => {
    if (!isRight) {
      // Try again: clear the marks, keep the question.
      setChoice(null);
      setPhase("answering");
      setFocusTarget("options");
      return;
    }
    if (isLast) {
      finish(firstTry.filter(Boolean).length);
      return;
    }
    setIndex(index + 1);
    setChoice(null);
    setPhase("answering");
    setFocusTarget("options");
  };

  const restart = () => {
    setIndex(0);
    setChoice(null);
    setFirstTry([]);
    setPhase("answering");
    setFocusTarget("options");
  };

  const goNext = () => {
    const href = nextHref();
    if (href) router.push(href);
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (phase === "checked" && e.key === "Enter" && !(e.target instanceof HTMLButtonElement)) {
      e.preventDefault();
      advance();
      return;
    }
    if (phase !== "answering") return;
    const n = Number(e.key);
    if (Number.isInteger(n) && n >= 1 && n <= q.options.length) {
      e.preventDefault();
      setChoice(n - 1);
      optionsRef.current?.querySelectorAll<HTMLInputElement>("input")[n - 1]?.focus();
    }
  };

  const header = (
    <div className="flex items-center justify-between gap-2 text-fg-muted">
      <p className="type-label">Check yourself</p>
      <p className="type-docs-caption" aria-live="polite">
        {phase === "end" ? `${total} questions` : `Question ${index + 1} of ${total}`}
      </p>
    </div>
  );

  const card = "flex max-w-docs-content flex-col gap-5 rounded-card border border-subtle bg-surface p-6";

  if (phase === "end") {
    const href = typeof document === "undefined" ? undefined : nextHref();
    return (
      <section aria-label="Check yourself" className={card}>
        {header}
        <div ref={endRef} tabIndex={-1} className="flex flex-col gap-5 outline-none">
          <div className="flex items-center gap-4">
            <p className="type-docs-h1 text-fg-primary">
              {score} of {total}
            </p>
            {passed ? (
              <span className="inline-flex items-center gap-1 rounded-full border border-success-border bg-success-bg px-2 py-0.5 type-docs-caption text-success-fg">
                <CircleCheck aria-hidden size={12} strokeWidth={1.5} />
                You passed
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 rounded-full border border-default bg-raised px-2 py-0.5 type-docs-caption text-fg-secondary">
                <RotateCcw aria-hidden size={12} strokeWidth={1.5} />
                Not passed yet
              </span>
            )}
          </div>
          <p className="type-docs-small text-fg-secondary">
            {passed
              ? "Your score is saved in this browser."
              : `You need ${Math.ceil(total * PASS)} of ${total} to pass. Read the lesson again, then retake the quiz. Your best score is kept.`}
          </p>
          <ProgressBar value={(score / total) * 100} label="Quiz score" />
        </div>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="type-docs-caption text-fg-muted">
            {passed ? "Lesson complete" : `Best score ${Math.max(saved?.best ?? 0, score)} of ${total}`}
          </p>
          <div className="flex items-center gap-2">
            {passed ? (
              <>
                <button type="button" onClick={restart} className={buttonClass("ghost")}>
                  Retake quiz
                </button>
                {href ? (
                  <button type="button" onClick={goNext} className={buttonClass("primary")}>
                    Next lesson
                  </button>
                ) : null}
              </>
            ) : (
              <>
                <button
                  type="button"
                  onClick={() => window.scrollTo({ top: 0 })}
                  className={buttonClass("ghost")}
                >
                  Review the lesson
                </button>
                <button type="button" onClick={restart} className={buttonClass("primary")}>
                  Retake quiz
                </button>
              </>
            )}
          </div>
        </div>
        {!passed && href ? (
          <a href={href} className="inline-flex min-h-8 items-center gap-2 self-start type-docs-small text-accent-fg underline">
            Continue anyway — your best score is saved
            <ArrowRight aria-hidden size={16} strokeWidth={1.5} />
          </a>
        ) : null}
      </section>
    );
  }

  return (
    <section aria-label="Check yourself" className={card} onKeyDown={onKeyDown}>
      {header}
      {index === 0 && phase === "answering" && saved?.passedOn ? (
        <Callout type="note" title="Passed before">
          You passed this quiz on {formatDate(saved.passedOn, false)} with {saved.best ?? saved.score} of {saved.total}. Retake it any
          time; your best score is kept.
        </Callout>
      ) : null}
      <fieldset key={index} className="flex flex-col gap-5">
        <legend className="mb-5 type-docs-h4 text-fg-primary">{q.prompt}</legend>
        <div ref={optionsRef} role="radiogroup" aria-label={q.prompt} className="flex flex-col gap-2">
          {q.options.map((o, oi) => {
            const selected = choice === oi;
            const showResult = phase === "checked" && selected;
            const state = showResult ? (o.correct ? "correct" : "wrong") : selected ? "selected" : "default";
            const box = {
              default: "border-default hover:border-control hover:bg-raised",
              selected: "border-accent-bg bg-accent-subtle",
              correct: "border-success-border bg-success-bg",
              wrong: "border-danger-border bg-danger-bg",
            }[state];
            return (
              <label
                key={oi}
                className={`flex min-h-docs-quiz-option cursor-pointer items-center gap-3 rounded-button border px-4 py-3 transition-colors duration-fast ease-docs-out has-[:focus-visible]:shadow-focus has-[:disabled]:cursor-default ${box}`}
              >
                <input
                  type="radio"
                  name={groupName}
                  className="sr-only"
                  checked={selected}
                  disabled={phase === "checked"}
                  onChange={() => setChoice(oi)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      check();
                    }
                  }}
                />
                {state === "correct" ? (
                  <CircleCheck aria-hidden size={16} strokeWidth={1.5} className="shrink-0 text-success-fg" />
                ) : state === "wrong" ? (
                  <CircleX aria-hidden size={16} strokeWidth={1.5} className="shrink-0 text-danger-fg" />
                ) : (
                  <span
                    aria-hidden
                    className={`flex size-4 shrink-0 items-center justify-center rounded-full border-[1.5px] ${
                      selected ? "border-accent-bg" : "border-control"
                    }`}
                  >
                    <span
                      className={`size-2 rounded-full bg-accent-bg transition-[opacity,transform] duration-fast ease-docs-out ${
                        selected ? "scale-100 opacity-100" : "scale-60 opacity-0"
                      }`}
                    />
                  </span>
                )}
                <span className="flex-1 type-docs-small text-fg-primary">{o.label}</span>
                {state === "correct" ? (
                  <span className="type-docs-caption text-success-fg">Correct</span>
                ) : state === "wrong" ? (
                  <span className="type-docs-caption text-danger-fg">Your answer</span>
                ) : (
                  <Keycap>{oi + 1}</Keycap>
                )}
              </label>
            );
          })}
        </div>
      </fieldset>

      {phase === "checked" ? (
        <>
          <div
            ref={resultRef}
            tabIndex={-1}
            role="status"
            className={`flex items-start gap-3 rounded-button border px-4 py-3 outline-none transition-[opacity,transform] duration-base ease-docs-out starting:translate-y-1 starting:opacity-0 ${
              isRight ? "border-success-border bg-success-bg" : "border-danger-border bg-danger-bg"
            }`}
          >
            <span className="flex pt-0.5">
              {isRight ? (
                <CircleCheck aria-hidden size={16} strokeWidth={1.5} className="text-success-fg" />
              ) : (
                <CircleX aria-hidden size={16} strokeWidth={1.5} className="text-danger-fg" />
              )}
            </span>
            <div className="flex flex-1 flex-col gap-0.5">
              <p className={`type-docs-button ${isRight ? "text-success-fg" : "text-danger-fg"}`}>
                {isRight ? "Correct" : "Not quite"}
              </p>
              {q.why ? <p className="type-docs-small text-fg-secondary">{q.why}</p> : null}
            </div>
          </div>
          <div className="flex items-center justify-between gap-3">
            <p className="type-docs-caption text-fg-muted">
              ↵ {isRight ? (isLast ? "see results" : "next question") : "try again"}
            </p>
            <button
              type="button"
              onClick={advance}
              className={buttonClass("primary")}
            >
              {isRight ? (isLast ? "See results" : "Next question") : "Try again"}
            </button>
          </div>
        </>
      ) : (
        <div className="flex items-center justify-between gap-3">
          <p className="type-docs-caption text-fg-muted">
            {choice === null ? `Choose an answer first · 1–${q.options.length} to pick` : `1–${q.options.length} to pick · ↵ to check`}
          </p>
          <button type="button" onClick={check} disabled={choice === null} className={buttonClass("primary")}>
            Check
          </button>
        </div>
      )}
    </section>
  );
}
