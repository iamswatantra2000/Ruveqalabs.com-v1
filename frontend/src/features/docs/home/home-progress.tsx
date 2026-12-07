"use client";

import { Clock } from "lucide-react";
import Link from "next/link";

import { lessonStatusOf, useProgress } from "@/features/docs/progress/store";
import { ProgressBar, SectionCard, type Status } from "@/features/docs/shell/parts";

export type HomeLesson = { href: string; title: string; order: number; time?: string };

const PRIMARY =
  "flex h-control-lg shrink-0 items-center justify-center rounded-button bg-accent-bg px-5 type-docs-button text-fg-on-accent transition-colors duration-fast hover:bg-accent-hover";

function useTrackProgress(lessons: HomeLesson[]) {
  const progress = useProgress();
  const statuses = lessons.map((l) => ({ ...l, status: lessonStatusOf(progress, l.href) }));
  const done = statuses.filter((l) => l.status === "done").length;
  const next = statuses.find((l) => l.status === "in-progress") ?? statuses.find((l) => l.status === "not-started");
  const fresh = progress.visited.length === 0 && progress.complete.length === 0;
  return { done, next, fresh };
}

/** D01 top card: "Continue where you left off" (returning, 81:2) or "New here?" (first visit,
 *  81:404, no progress in this browser). */
export function HomeContinue({ lessons, quickStart }: { lessons: HomeLesson[]; quickStart: { href: string; time?: string } }) {
  const { done, next, fresh } = useTrackProgress(lessons);
  const card = "flex items-center gap-4 rounded-card border border-default bg-surface px-6 py-5";
  if (fresh) {
    return (
      <section aria-labelledby="home-new" className={card}>
        <div className="flex min-w-0 flex-1 flex-col gap-1.5">
          <p className="type-label text-fg-muted">New here?</p>
          <h2 id="home-new" className="type-docs-h4 text-fg-primary">
            Take your first 8D through the demo plant
          </h2>
          <p className="type-docs-small text-fg-secondary">Quick start · {quickStart.time ?? "15 min"} · fake data, no account needed</p>
        </div>
        <Link href={quickStart.href} className={PRIMARY}>
          Start the quick start
        </Link>
      </section>
    );
  }
  if (!next) {
    return (
      <section aria-labelledby="home-done" className={card}>
        <div className="flex min-w-0 flex-1 flex-col gap-1.5">
          <p className="type-label text-fg-muted">Learn track</p>
          <h2 id="home-done" className="type-docs-h4 text-fg-primary">
            You&apos;ve done every available lesson
          </h2>
          <p className="type-docs-small text-fg-secondary">
            {done} of {lessons.length} available lessons done · more are coming soon
          </p>
          <ProgressBar value={100} label="Learn track progress" className="w-80" />
        </div>
        <Link href="/docs/reference/glossary" className={PRIMARY}>
          Browse the glossary
        </Link>
      </section>
    );
  }
  return (
    <section aria-labelledby="home-continue" className={card}>
      <div className="flex min-w-0 flex-1 flex-col gap-1.5">
        <p className="type-label text-fg-muted">Continue where you left off</p>
        <h2 id="home-continue" className="type-docs-h4 text-fg-primary">
          {next.title}
        </h2>
        <p className="type-docs-small text-fg-secondary">
          Lesson {next.order}
          {next.time ? ` · ${next.time}` : ""} · {done} of {lessons.length} available lessons done
        </p>
        <ProgressBar value={(done / lessons.length) * 100} label="Learn track progress" className="w-80" />
      </div>
      <Link href={next.href} className={PRIMARY} aria-label={`Continue: ${next.title}`}>
        Continue
      </Link>
    </section>
  );
}

/** D01 "Start here" section card: status and lessons done follow progress. */
export function StartHereCard({ lessons, guides, firstGuide }: { lessons: HomeLesson[]; guides: number; firstGuide: { href: string; title: string } }) {
  const { done, fresh } = useTrackProgress(lessons);
  const status: Status = fresh ? "not-started" : done === lessons.length ? "done" : "in-progress";
  return (
    <SectionCard
      href="/docs/learn"
      eyebrow="Start here"
      status={status}
      title="Get started and learn"
      blurb="What Ruveqalabs is, a 15-minute quick start, and the Learn track on quality and MES."
      meta={
        <>
          <span className="flex items-center gap-2">
            <Clock aria-hidden size={14} strokeWidth={1.5} />
            {guides} guides · {lessons.length} lessons
          </span>
          <span>{fresh ? `Start: ${firstGuide.title}` : `${done} of ${lessons.length} lessons done`}</span>
        </>
      }
      progress={fresh ? undefined : (done / lessons.length) * 100}
    />
  );
}
