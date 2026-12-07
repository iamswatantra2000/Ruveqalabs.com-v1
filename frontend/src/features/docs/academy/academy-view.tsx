"use client";

import { Award, Lock } from "lucide-react";
import Link from "next/link";

import { lessonStatusOf, useProgress } from "@/features/docs/progress/store";
import type { ProgressData } from "@/features/docs/progress/types";
import { ProgressBar, StatusPill, type Status } from "@/features/docs/shell/parts";

export type AcademyItem = {
  title: string;
  order?: number;
  href?: string;
  quizId?: string;
  quizSize?: number;
  /** Tutorials count steps instead of a quiz. */
  steps?: { id: string; total: number };
};
export type AcademyPath = { id: string; title: string; blurb: string; badge: string; items: AcademyItem[]; unit: "pages" | "lessons" };

const PRIMARY =
  "flex h-control-lg shrink-0 items-center justify-center rounded-button bg-accent-bg px-5 type-docs-button text-fg-on-accent transition-colors duration-fast hover:bg-accent-hover";

function itemState(item: AcademyItem, p: ProgressData): { status: Status; note: string } {
  if (!item.href) return { status: "coming-soon", note: "" };
  const status = lessonStatusOf(p, item.href);
  if (item.steps) {
    const ticked = p.steps[item.steps.id]?.length ?? 0;
    const all = ticked >= item.steps.total;
    return { status: all ? "done" : ticked > 0 ? "in-progress" : status, note: `${ticked} of ${item.steps.total} steps` };
  }
  const q = item.quizId ? p.quiz[item.quizId] : undefined;
  if (q) return { status, note: item.order ? `Best ${q.best ?? q.score} of ${q.total}` : `Quiz ${q.best ?? q.score} of ${q.total}` };
  if (status === "in-progress") return { status, note: "Quiz not taken yet" };
  return { status, note: item.quizSize ? `Quiz · ${item.quizSize} questions` : "" };
}

/** D11 Academy progress (P2, Figma 85:8635; empty visitor 96:12528): stat tiles, one card per
 *  path with its badge (earned or locked, always with words), and per-lesson status and best
 *  score. Progress lives in this browser; account sync isn't built, and the copy says so. */
export function AcademyView({ paths, signedIn, forceError }: { paths: AcademyPath[]; signedIn: boolean; forceError?: boolean }) {
  const p = useProgress();
  const lessons = paths.flatMap((x) => x.items).filter((i) => i.order && i.href);
  const done = lessons.filter((l) => lessonStatusOf(p, l.href!) === "done").length;
  const passed = Object.values(p.quiz).filter((q) => q.passedOn).length;
  const bestEntry = lessons
    .map((l) => ({ l, q: l.quizId ? p.quiz[l.quizId] : undefined }))
    .filter((x) => x.q)
    .sort((a, b) => (b.q!.best ?? b.q!.score) / b.q!.total - (a.q!.best ?? a.q!.score) / a.q!.total || b.q!.total - a.q!.total)[0];
  const states = paths.map((path) => {
    const rows = path.items.map((i) => ({ i, s: itemState(i, p) }));
    const avail = rows.filter((r) => r.i.href);
    const doneN = avail.filter((r) => r.s.status === "done").length;
    const soonN = rows.length - avail.length;
    const earned = soonN === 0 && doneN === avail.length && avail.length > 0;
    return { path, rows, avail, doneN, soonN, earned };
  });
  const badges = states.filter((s) => s.earned).length;
  const fresh = p.visited.length === 0 && p.complete.length === 0;
  const next = lessons.find((l) => lessonStatusOf(p, l.href!) === "in-progress") ?? lessons.find((l) => lessonStatusOf(p, l.href!) === "not-started");

  if (forceError) {
    return (
      <p className="rounded-card border border-warning-border bg-warning-bg px-5 py-4 type-docs-small text-fg-secondary">
        Your progress didn&apos;t load. Lessons and quizzes still work; try this page again in a moment.
      </p>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-start gap-6">
        <p className="flex-1 type-docs-lead text-fg-secondary">
          Paths, lessons done and your best quiz scores. Saved in this browser
          {signedIn ? "; saving to your account is coming soon." : "."}
          {signedIn ? null : (
            <>
              {" "}
              <Link href="/sign-in" className="text-fg-primary underline decoration-strong underline-offset-3">
                Sign in
              </Link>{" "}
              to keep it on any device.
            </>
          )}
        </p>
        {next ? (
          <Link href={next.href!} className={PRIMARY}>
            {fresh ? "Start" : "Continue"}: Lesson {next.order} · {next.title}
          </Link>
        ) : null}
      </div>

      {fresh ? (
        <section className="flex flex-col items-start gap-3 rounded-card border border-default bg-surface px-6 py-6">
          <h2 className="type-docs-h4 text-fg-primary">Nothing started yet</h2>
          <p className="type-docs-small text-fg-secondary">
            Lessons you open, quizzes you pass and steps you tick show up here. Start with the Learn track or the quick start.
          </p>
          <Link href="/docs/learn" className="type-docs-button text-accent-fg hover:underline">
            Start the Learn track
          </Link>
        </section>
      ) : (
        <ul className="grid grid-cols-4 gap-4">
          {[
            [`${done} of ${lessons.length}`, "available lessons done"],
            [String(passed), "quizzes passed"],
            [bestEntry ? `${bestEntry.q!.best ?? bestEntry.q!.score} of ${bestEntry.q!.total}` : "–", bestEntry ? `best score · ${bestEntry.l.title.split(",")[0]}` : "no quiz yet"],
            [String(badges), badges === 1 ? "badge" : badges ? "badges" : "badges yet"],
          ].map(([n, label]) => (
            <li key={label} className="flex flex-col gap-1 rounded-card border border-subtle bg-surface p-4">
              <span className="type-docs-stat text-fg-primary">{n}</span>
              <span className="type-docs-caption text-fg-muted">{label}</span>
            </li>
          ))}
        </ul>
      )}

      {states.map(({ path, rows, avail, doneN, soonN, earned }) => (
        <section key={path.id} aria-labelledby={`path-${path.id}`} className="flex flex-col gap-4 rounded-card border border-subtle bg-surface px-6 py-6">
          <div className="flex items-start gap-6">
            <div className="flex flex-1 flex-col gap-1">
              <h2 id={`path-${path.id}`} className="type-docs-h3 text-fg-primary">
                {path.title}
              </h2>
              <p className="type-docs-small text-fg-secondary">{path.blurb}</p>
            </div>
            <div className={`flex items-center gap-3 rounded-full border py-2 pr-4 pl-2 ${earned ? "border-success-border bg-success-bg" : "border-default"}`}>
              <span className={`flex size-7 items-center justify-center rounded-full border ${earned ? "border-success-border text-success-fg" : "border-default text-fg-muted"}`}>
                {earned ? <Award aria-hidden size={16} strokeWidth={1.5} /> : <Lock aria-hidden size={16} strokeWidth={1.5} />}
              </span>
              <span className="flex flex-col">
                <span className={`type-docs-caption ${earned ? "text-success-fg" : "text-fg-secondary"}`}>{path.badge}</span>
                <span className="type-docs-caption text-fg-muted">
                  {earned ? "Badge earned" : soonN ? `Opens when lesson ${rows.find((r) => !r.i.href)?.i.order ?? ""} is out` : path.id === "get-started" ? "Finish the quick start to earn it" : `${avail.length - doneN} ${avail.length - doneN === 1 ? "lesson" : "lessons"} to go`}
                </span>
              </span>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <ProgressBar value={(doneN / Math.max(1, avail.length)) * 100} label={`${path.title} progress`} />
            <span className="type-docs-caption text-fg-secondary">
              {doneN} of {avail.length} {path.unit} done{soonN ? ` · ${soonN} coming soon` : ""}
            </span>
          </div>
          <ul className="flex flex-col">
            {rows.map(({ i, s }) => (
              <li key={i.title} className="flex items-center gap-4 border-t border-subtle py-3">
                {i.order ? <span className="w-6 type-docs-code text-fg-muted">{String(i.order).padStart(2, "0")}</span> : null}
                {i.href ? (
                  <Link href={i.href} className="flex-1 type-docs-small text-fg-secondary hover:text-fg-primary">
                    {i.title}
                  </Link>
                ) : (
                  <span className="flex-1 type-docs-small text-fg-muted">{i.title}</span>
                )}
                {s.note ? <span className="type-docs-caption text-fg-secondary">{s.note}</span> : null}
                <StatusPill status={s.status} />
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
