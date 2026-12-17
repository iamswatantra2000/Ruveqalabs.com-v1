"use client";

import { CircleHelp, LoaderCircle, OctagonX } from "lucide-react";
import { useId, useState } from "react";

import { num } from "./format";
import { btn } from "@/features/ncr/flow-ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ImportDetail, type ImportQuestion } from "@/lib/api/types";

const DAY_PART = /^\S+/;

function title(q: ImportQuestion): string {
  return q.key === "date_order" ? `Which date is ${DAY_PART.exec(q.value)?.[0] ?? q.value}?` : `Which number is ${q.value}?`;
}

/** What choosing an option says about the whole file. */
function meaning(q: ImportQuestion, option: string): string {
  if (q.key === "date_order") return option === "dmy" ? "Day first" : "Month first";
  const mark = q.value.includes(",") ? "," : ".";
  const name = mark === "," ? "comma" : "point";
  return option === mark ? `The ${name} is the decimal mark` : `The ${name} separates thousands`;
}

/** The file could mean two things and nothing in it settles which, so the person says. Nothing
 *  is preselected: a habit click here would load wrong evidence. Used on the import's own page
 *  and inside Raise NCR. */
export function FormatQuestions({ job, onAnswered, onCancel }: { job: ImportDetail; onAnswered: (job: ImportDetail) => void | Promise<void>; onCancel?: () => void }) {
  const id = useId();
  const [picked, setPicked] = useState<Record<string, string>>(job.read_as);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const complete = job.questions.every((q) => picked[q.key]);

  async function save() {
    setBusy(true);
    setProblem(null);
    try {
      await onAnswered(await apiPost<ImportDetail>(`/imports/${job.id}/format`, picked));
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-labelledby={`${id}-h`} className="flex flex-col gap-5 app-card p-5">
      <div className="flex items-start gap-3">
        <CircleHelp aria-hidden size={20} strokeWidth={1.5} className="mt-0.5 shrink-0 text-accent-fg" />
        <div className="flex flex-col gap-1">
          <h2 id={`${id}-h`} className="type-title-3 text-fg-primary">
            {job.questions.length === 1 ? "One question about this file" : `${job.questions.length} questions about this file`}
          </h2>
          <p className="type-body-sm text-fg-secondary">
            The file can be read two ways. A wrong reading would put the wrong evidence in your 8D, so please check with whoever made the export if you
            aren&apos;t sure.
          </p>
        </div>
      </div>
      {job.questions.map((q) => (
        <fieldset key={q.key} disabled={busy} className="flex flex-col gap-2.5">
          <legend className="mb-2.5 type-body font-medium text-fg-primary">{title(q)}</legend>
          <div className="grid gap-2.5 sm:grid-cols-2">
            {q.options.map((o) => (
              <label
                key={o.value}
                className="flex cursor-pointer items-center gap-3 rounded-[12px] border border-default bg-surface px-4 py-3 duration-fast hover:border-strong has-checked:border-accent-fg has-checked:bg-accent-subtle has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-accent-fg"
              >
                <input
                  type="radio"
                  name={`${id}-${q.key}`}
                  checked={picked[q.key] === o.value}
                  onChange={() => setPicked((p) => ({ ...p, [q.key]: o.value }))}
                  className="size-5 shrink-0 accent-accent-bg"
                />
                <span className="flex flex-col">
                  <span className="type-body font-medium text-fg-primary tnum">{o.reads_as}</span>
                  <span className="type-body-sm text-fg-secondary">{meaning(q, o.value)}</span>
                </span>
              </label>
            ))}
          </div>
          <p className="type-caption text-fg-muted tnum">
            First seen in {q.sheet}, row {num(q.row)}, column {q.column}
            {q.count > 1 ? `. Your answer is used for all ${num(q.count)} like it.` : "."}
          </p>
        </fieldset>
      ))}
      {problem && (
        <p role="alert" className="flex items-start gap-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          {problem}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={btn.primarySm} disabled={!complete || busy} onClick={() => void save()}>
          {busy && <LoaderCircle aria-hidden size={16} className="animate-spin" />}
          {busy ? "Checking…" : "Use this and check the file"}
        </button>
        {onCancel && (
          <button type="button" className={btn.ghostSm} disabled={busy} onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </section>
  );
}

/** "Dates are read day first: 05/11/2026 is 5 November 2026." with a way to change it. */
export function FormatAnswer({ job, onChange }: { job: ImportDetail; onChange?: () => void }) {
  if (job.questions.length === 0) return null;
  return (
    <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1 type-body-sm text-fg-secondary">
      {job.questions.map((q) => {
        const o = q.options.find((x) => x.value === job.read_as[q.key]);
        return o ? (
          <span key={q.key} className="tnum">
            You said {q.key === "date_order" ? (DAY_PART.exec(q.value)?.[0] ?? q.value) : q.value} is {o.reads_as}.
          </span>
        ) : null;
      })}
      {onChange && (
        <button type="button" onClick={onChange} className="font-medium text-accent-fg hover:underline">
          Change
        </button>
      )}
    </div>
  );
}
