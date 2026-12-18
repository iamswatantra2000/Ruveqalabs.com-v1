"use client";

import { CircleCheck, LoaderCircle } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useId, useState } from "react";

import { num, time } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type FloorTask } from "@/lib/api/types";

const POLL_MS = 10000;

/** Floor tablet containment list (Figma 6:358): one card per sorting task, 48 px targets.
 *  New tasks from the office appear by themselves (refresh every 10 s). */
export function FloorTasks({ items }: { items: FloorTask[] }) {
  const router = useRouter();
  useEffect(() => {
    const timer = setInterval(() => router.refresh(), POLL_MS);
    return () => clearInterval(timer);
  }, [router]);

  const open = items.filter((f) => f.task.status === "open");
  const done = items.filter((f) => f.task.status === "done");
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="type-floor-title-1 text-fg-primary">Containment tasks</h1>
        <p className="type-floor-body-sm text-fg-secondary">
          {open.length ? `${num(open.length)} to check. Hold every part from the suspect range, then tick the task.` : "Nothing to check right now."}
        </p>
      </div>
      {open.length > 0 && (
        <ul className="flex flex-col gap-4">
          {open.map((f) => (
            <TaskCard key={f.task.id} item={f} />
          ))}
        </ul>
      )}
      {done.length > 0 && (
        <section aria-labelledby="done" className="flex flex-col gap-2">
          <h2 id="done" className="type-floor-label text-fg-muted">
            Checked
          </h2>
          <ul className="flex flex-col rounded-card border border-default bg-surface px-5">
            {done.map((f) => (
              <li key={f.task.id} className="flex items-center justify-between gap-4 border-b border-default py-4 last:border-b-0">
                <span className="flex flex-col">
                  <span className="type-floor-body text-fg-primary">{f.task.title}</span>
                  <span className="type-floor-caption text-fg-secondary">
                    {f.ncr_number} · checked by {f.task.done_by ?? "—"}
                    {f.task.done_at ? ` · ${time(f.task.done_at, f.time_zone)}` : ""}
                  </span>
                </span>
                <span className="inline-flex h-8 items-center gap-1.5 rounded-full border border-success-border bg-success-bg px-3 type-floor-caption font-medium text-success-fg">
                  <CircleCheck aria-hidden size={16} />
                  Checked
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

function TaskCard({ item }: { item: FloorTask }) {
  const id = useId();
  const router = useRouter();
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const t = item.task;

  async function tick() {
    setBusy(true);
    setProblem(null);
    try {
      await apiPost(`/containment-tasks/${t.id}/done`, { note: note.trim() || null });
      router.refresh();
    } catch (err) {
      setBusy(false);
      setProblem(err instanceof ApiError ? err.message : "Couldn't save. Try again.");
    }
  }

  return (
    <li className="flex flex-col gap-4 rounded-card border border-default bg-surface p-5">
      <div className="flex flex-col gap-1">
        <p className="type-floor-label text-fg-muted">Containment · {item.ncr_number}</p>
        <h2 className="type-floor-title-1 text-fg-primary">{t.title}</h2>
        <p className="type-floor-body text-fg-secondary">
          {num(t.parts)} suspect {item.numbers.length > 0 ? "pieces" : "parts"} in{" "}
          {t.location === "STOCK" && item.numbers.length > 0 ? "stock" : <span className="font-mono text-fg-primary">{t.location}</span>}
          {item.numbers.length > 0 ? (
            <>
              {" "}
              · <span className="font-mono text-fg-primary">{item.numbers.slice(0, 12).join(", ")}</span>
              {item.numbers.length > 12 ? ` and ${num(item.numbers.length - 12)} more` : ""}
            </>
          ) : item.first_serial && item.last_serial ? (
            <>
              {" "}
              · serials <span className="font-mono text-fg-primary">{item.first_serial}</span> to <span className="font-mono text-fg-primary">{item.last_serial}</span>
            </>
          ) : null}
        </p>
      </div>
      {problem && (
        <p role="alert" className="type-floor-body-sm text-danger-fg">
          {problem}
        </p>
      )}
      <div className="flex flex-wrap items-end gap-3">
        <div className="flex min-w-64 flex-1 flex-col gap-1.5">
          <label htmlFor={`${id}-n`} className="type-floor-label text-fg-secondary">
            Note <span className="font-normal text-fg-muted">(optional)</span>
          </label>
          <input
            id={`${id}-n`}
            value={note}
            maxLength={500}
            placeholder="e.g. 448 held, bins W-12 to W-14"
            onChange={(e) => setNote(e.target.value)}
            className="h-control-floor rounded-input border border-control bg-surface px-3 type-floor-body text-fg-primary outline-none placeholder:text-fg-muted focus:border-accent-fg focus:shadow-focus"
          />
        </div>
        <button
          type="button"
          onClick={() => void tick()}
          disabled={busy}
          className="flex h-control-floor min-w-44 items-center justify-center gap-2 rounded-button bg-accent-bg px-5 type-floor-body font-semibold text-fg-on-accent hover:bg-accent-hover disabled:opacity-60"
        >
          {busy && <LoaderCircle aria-hidden size={20} className="animate-spin" />}
          Mark checked
        </button>
      </div>
    </li>
  );
}
