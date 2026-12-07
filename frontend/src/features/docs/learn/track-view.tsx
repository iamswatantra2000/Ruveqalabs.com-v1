"use client";

import { Info, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useState, type ReactNode } from "react";

import type { TrackModule } from "@/features/docs/content/learn-track";
import { lessonStatusOf, useProgress, useStorageAvailable } from "@/features/docs/progress/store";
import type { ProgressData } from "@/features/docs/progress/types";
import { LessonCard, ProgressBar, Toast, type Status } from "@/features/docs/shell/parts";

const PRIMARY =
  "flex h-control-lg shrink-0 items-center justify-center rounded-button bg-accent-bg px-5 type-docs-button text-fg-on-accent transition-colors duration-fast hover:bg-accent-hover";

function minutes(time?: string) {
  return Number(/\d+/.exec(time ?? "")?.[0] ?? 0);
}

function lessonMeta(l: TrackModule["lessons"][number], progress: ProgressData): { status: Status; quiz?: string; value?: number } {
  if (!l.href) return { status: "coming-soon" };
  const status = lessonStatusOf(progress, l.href);
  const result = l.quizId ? progress.quiz[l.quizId] : undefined;
  const quiz = result ? `Quiz ${result.best ?? result.score} of ${result.total}` : status === "in-progress" ? "Quiz not taken yet" : l.quizSize ? `Quiz · ${l.quizSize} questions` : undefined;
  if (status === "done") return { status, quiz, value: 100 };
  if (status === "in-progress") return { status, quiz, value: Math.max(10, Math.round((progress.depth[l.href] ?? 0) * 100)) };
  return { status, quiz };
}

/** D02 body (Figma 82:1147, 96:14918 storage blocked, 96:15109 all done): progress card with the
 *  one primary action, three modules of lesson cards (Coming soon cards are not links), and the
 *  "Next up" rail. Everything follows the progress layer. */
export function TrackView({ modules, signedIn, header }: { modules: TrackModule[]; signedIn: boolean; header: ReactNode }) {
  const progress = useProgress();
  const available = useStorageAvailable();
  const [toast, setToast] = useState(true);
  const lessons = modules.flatMap((m) => m.lessons);
  const written = lessons.filter((l) => l.href);
  const soon = lessons.length - written.length;
  const statuses = written.map((l) => ({ l, s: lessonStatusOf(progress, l.href!) }));
  const done = statuses.filter((x) => x.s === "done").length;
  const queue = [...statuses.filter((x) => x.s === "in-progress"), ...statuses.filter((x) => x.s === "not-started")].map((x) => x.l);
  const next = queue[0];
  const fresh = progress.visited.length === 0 && progress.complete.length === 0;

  return (
    <div className="flex gap-docs-gap">
      <div className="flex w-docs-content min-w-0 flex-col gap-10 [[data-density=floor]_&]:w-full">
        {header}
        <section aria-labelledby="progress-h" className="flex flex-col gap-3 rounded-card border border-default bg-surface px-6 py-5">
          <div className="flex items-center gap-6">
            <div className="flex min-w-0 flex-1 flex-col gap-1.5">
              <p className="type-label text-fg-muted">Your progress</p>
              <h2 id="progress-h" className="type-docs-h4 text-fg-primary">
                {done} of {written.length} available lessons done · {soon} coming soon
              </h2>
              <ProgressBar value={(done / Math.max(1, written.length)) * 100} label="Learn track progress" className="w-full max-w-90" />
            </div>
            {next ? (
              <Link href={next.href!} className={PRIMARY}>
                {fresh ? "Start" : "Continue"}: Lesson {next.order} · {next.title}
              </Link>
            ) : (
              <Link href="/docs/reference/glossary" className={PRIMARY}>
                Browse the glossary
              </Link>
            )}
          </div>
          {available ? (
            <p className="flex items-center gap-2 type-docs-small text-fg-secondary">
              <Info aria-hidden size={16} strokeWidth={1.5} className="shrink-0 text-fg-muted" />
              {signedIn ? (
                "Progress saved in this browser. Saving it to your account is coming soon."
              ) : (
                <span>
                  Progress saved in this browser.{" "}
                  <Link href="/sign-in" className="text-fg-primary underline decoration-strong underline-offset-3 hover:decoration-current">
                    Sign in
                  </Link>{" "}
                  to keep it on any device.
                </span>
              )}
            </p>
          ) : (
            <p className="flex items-center gap-2 type-docs-small text-fg-secondary">
              <TriangleAlert aria-hidden size={16} strokeWidth={1.5} className="shrink-0 text-warning-fg" />
              Progress can&apos;t be saved in this browser, so it won&apos;t be here next time. Lessons still work.
            </p>
          )}
          {!next ? <p className="type-docs-small text-fg-secondary">You&apos;ve done every lesson written so far. New lessons appear here as they ship.</p> : null}
        </section>

        {modules.map((m) => {
          const writtenM = m.lessons.filter((l) => l.href);
          const soonM = m.lessons.length - writtenM.length;
          const mins = writtenM.reduce((n, l) => n + minutes(l.time), 0);
          const meta = writtenM.length
            ? [`${writtenM.length} lessons`, `${mins} min`, soonM ? `${soonM} coming soon` : null].filter(Boolean).join(" · ")
            : `${m.lessons.length} lessons · coming soon`;
          return (
            <section key={m.n} aria-labelledby={`module-${m.n}`} className="flex flex-col gap-4">
              <div className="flex items-baseline gap-3">
                <h2 id={`module-${m.n}`} className="type-docs-h2 text-fg-primary">
                  Module {m.n} · {m.title}
                </h2>
                <span className="type-docs-caption text-fg-muted">{meta}</span>
              </div>
              <ul className="grid grid-cols-2 gap-6">
                {m.lessons.map((l) => {
                  const lm = lessonMeta(l, progress);
                  return (
                    <li key={l.order} className="flex [&>*]:flex-1">
                      <LessonCard
                        eyebrow={`Lesson ${l.order}`}
                        status={lm.status}
                        title={l.title}
                        blurb={l.blurb}
                        time={l.time}
                        quiz={lm.quiz}
                        progress={lm.value}
                        href={l.href}
                      />
                    </li>
                  );
                })}
              </ul>
            </section>
          );
        })}
      </div>

      <aside aria-labelledby="next-up" className="ml-4 hidden w-docs-toc shrink-0 flex-col gap-3 self-start xl:flex [[data-density=floor]_&]:hidden">
        <h2 id="next-up" className="type-label text-fg-muted">
          Next up
        </h2>
        {queue.length === 0 ? (
          <p className="border-l border-default pl-3 type-docs-small text-fg-secondary">Nothing left for now. More lessons are coming.</p>
        ) : (
          <ul className="flex flex-col gap-3">
            {queue.slice(0, 2).map((l, i) => (
              <li key={l.order} className="border-l border-default pl-3">
                <Link href={l.href!} className="flex flex-col gap-0.5">
                  <span className="type-docs-caption text-fg-muted">{i === 0 ? `Lesson ${l.order}` : `Then lesson ${l.order}`}</span>
                  <span className="type-docs-small text-fg-secondary hover:text-fg-primary">
                    {l.title}
                    {l.time ? ` · ${l.time}` : ""}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </aside>

      {!available && toast ? <Toast kind="storage-blocked" duration={0} onDone={() => setToast(false)} /> : null}
    </div>
  );
}
