"use client";

import { Check, RotateCcw } from "lucide-react";
import { useRef, useState, type ReactNode } from "react";

import { buttonClass } from "./button-styles";
import { ProgressBar } from "./progress-bar";
import { useStepTicks } from "./progress-bridge";
import { useHydrated } from "./use-hydrated";

/** Docs/Steps + Docs/Step. Each step: numbered marker (→ tick when Done), connector to the next
 *  step, title, body, Done checkbox. Sticky progress header: bar + "n of m done" + Start over
 *  (inline confirm). Ticks are remembered per `id` via the progress interface; they count ticks,
 *  not position. Without JS: the same list, numbered, without boxes or header. */
export function StepsClient({ id, steps }: { id: string; steps: { title: string; body: ReactNode }[] }) {
  const hydrated = useHydrated();
  const { ticks, toggle, clear } = useStepTicks(id);
  const [confirming, setConfirming] = useState(false);
  const startOverRef = useRef<HTMLButtonElement>(null);

  const total = steps.length;
  const done = hydrated ? steps.filter((s) => ticks.has(s.title)).length : 0;
  const allDone = total > 0 && done === total;

  return (
    <div className="flex max-w-docs-content flex-col gap-6">
      {hydrated ? (
        <div className="sticky top-[calc(var(--docs-topbar-h)+8px)] z-10 flex min-h-12 flex-wrap items-center gap-4 rounded-card border border-subtle bg-surface px-4 py-3">
          <ProgressBar value={total ? (done / total) * 100 : 0} tone={allDone ? "success" : "accent"} label={`${id} progress`} />
          <p className="flex-1 type-docs-small text-fg-primary" aria-live="polite">
            {allDone ? `All ${total} done` : `${done} of ${total} done`}
          </p>
          {confirming ? (
            <span className="flex items-center gap-2 type-docs-small text-fg-secondary">
              Clear all ticks?
              <button
                type="button"
                autoFocus
                onClick={() => {
                  clear();
                  setConfirming(false);
                  startOverRef.current?.focus();
                }}
                className={buttonClass("secondary", "min-h-9 px-3")}
              >
                Clear
              </button>
              <button
                type="button"
                onClick={() => {
                  setConfirming(false);
                  startOverRef.current?.focus();
                }}
                className={buttonClass("ghost", "min-h-9 px-3")}
              >
                Cancel
              </button>
            </span>
          ) : (
            <button
              ref={startOverRef}
              type="button"
              disabled={done === 0}
              onClick={() => setConfirming(true)}
              className="inline-flex min-h-docs-target items-center gap-2 rounded-button px-2 type-docs-small text-fg-muted transition-colors duration-fast hover:text-fg-primary disabled:opacity-45"
            >
              <RotateCcw aria-hidden size={14} strokeWidth={1.5} />
              Start over
            </button>
          )}
        </div>
      ) : null}

      <ol className="flex list-none flex-col pl-0" aria-label="Steps">
        {steps.map((s, i) => {
          const isDone = hydrated && ticks.has(s.title);
          const last = i === total - 1;
          return (
            <li key={s.title} className="!mt-0 flex items-start gap-4">
              <div className="flex flex-col items-center gap-1 self-stretch">
                <span
                  className={`flex size-7 shrink-0 items-center justify-center rounded-full border-[1.5px] transition-colors duration-fast ease-docs-out ${
                    isDone ? "border-success-border bg-success-bg text-success-fg" : "border-control bg-canvas text-fg-secondary"
                  }`}
                >
                  {isDone ? (
                    <Check aria-hidden size={14} strokeWidth={1.5} />
                  ) : (
                    <span className="type-docs-button" aria-hidden>
                      {i + 1}
                    </span>
                  )}
                  <span className="sr-only">{isDone ? `Step ${i + 1}, done` : `Step ${i + 1}`}</span>
                </span>
                {last ? null : (
                  <span aria-hidden className={`w-0.5 flex-1 ${isDone ? "bg-success-border" : "bg-subtle"}`} />
                )}
              </div>
              <div className="flex min-w-0 flex-1 flex-col gap-2 pt-0.5 pb-8">
                <h3 className={`!m-0 type-docs-h4 ${isDone ? "text-fg-secondary" : "text-fg-primary"}`}>{s.title}</h3>
                <div className="type-docs-small text-fg-secondary [&_p+p]:mt-2 [&>*+*]:mt-2">{s.body}</div>
                {hydrated ? (
                  <label className="inline-flex min-h-docs-target cursor-pointer items-center gap-2 self-start rounded-input border border-subtle py-2 pr-3 pl-2 transition-colors duration-fast hover:border-default has-[:focus-visible]:shadow-focus">
                    <input type="checkbox" className="sr-only" checked={isDone} onChange={() => toggle(s.title)} />
                    <span
                      aria-hidden
                      className={`flex size-4 items-center justify-center rounded-docs-inline border-[1.5px] transition-colors duration-fast ease-docs-out [[data-density=floor]_&]:size-docs-checkbox ${
                        isDone ? "border-accent-bg bg-accent-bg text-fg-on-accent" : "border-control"
                      }`}
                    >
                      {isDone ? <Check size={12} strokeWidth={2} /> : null}
                    </span>
                    <span className={`type-docs-small ${isDone ? "text-fg-primary" : "text-fg-secondary"}`}>
                      Done<span className="sr-only">: {s.title}</span>
                    </span>
                  </label>
                ) : null}
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
