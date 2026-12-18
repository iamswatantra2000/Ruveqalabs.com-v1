"use client";

import { CircleCheck, Download, LoaderCircle, OctagonX, TriangleAlert, Upload } from "lucide-react";
import { useId, useRef, useState } from "react";

import { groupIssues, issuesCsv, num, splitMessage, where } from "@/features/imports/format";
import { FormatAnswer, FormatQuestions } from "@/features/imports/format-questions";
import { MatchColumns, ReadBack } from "@/features/imports/match-columns";
import { btn } from "@/features/ncr/flow-ui";
import { apiGetClient, apiPost, apiUpload } from "@/lib/api/client";
import { ApiError, type ImportDetail, type ImportJob, type NewNames } from "@/lib/api/types";

const ACCEPT = ".xlsx,.xls,.csv,.txt,.tsv,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

type State =
  | { at: "choose"; problem?: string }
  | { at: "checking"; file: string }
  | { at: "checked"; job: ImportDetail; matching?: boolean }
  | { at: "loading"; job: ImportDetail }
  | { at: "loaded"; job: ImportDetail; newNames: number };

/** The MES import inside the NCR flow (ADR-013): drop the export, it is checked row by row,
 *  then one button adds it to the plant data (with `autoAdd`, a file with no errors is added
 *  at once, so nobody moves on with a checked file that never reached the plant data). Same API and rules as the Imports page; the
 *  person never leaves the NCR. Errors show the first few fixes and the full list as CSV. */
export function InlineImport({
  plantId,
  maxMb,
  onLoaded,
  onBusy,
  autoAdd,
  compact,
}: {
  plantId: string;
  maxMb: number;
  onLoaded: (job: ImportJob) => void;
  onBusy?: (busy: boolean) => void;
  autoAdd?: boolean;
  /** Inside a card that already says what this is: one button instead of the drop area. */
  compact?: boolean;
}) {
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const [state, setState] = useState<State>({ at: "choose" });
  const [over, setOver] = useState(false);
  const [loadProblem, setLoadProblem] = useState<string | null>(null);

  async function send(file: File | undefined) {
    if (!file || state.at === "checking") return;
    if (file.size > maxMb * 1024 * 1024) return setState({ at: "choose", problem: `This file is over ${maxMb} MB. Export one week per file.` });
    setState({ at: "checking", file: file.name });
    const form = new FormData();
    form.set("plant_id", plantId);
    form.set("file", file);
    onBusy?.(true);
    try {
      const job = await apiUpload<ImportJob>("/imports", form);
      const detail = await apiGetClient<ImportDetail>(`/imports/${job.id}`);
      await checked(detail);
    } catch (err) {
      if (input.current) input.current.value = "";
      setState({ at: "choose", problem: err instanceof ApiError ? err.message : "Something went wrong. Try again." });
    } finally {
      onBusy?.(false);
    }
  }

  async function checked(job: ImportDetail) {
    // A layout's first file is read back by a person; after that, files load by themselves.
    if (autoAdd && job.status === "ready" && (!job.match || job.match.confirmed)) await load(job);
    else setState({ at: "checked", job });
  }

  async function load(job: ImportDetail) {
    setLoadProblem(null);
    setState({ at: "loading", job });
    onBusy?.(true); // answering the format question loads too: don't move on before it's done
    try {
      await apiPost(`/imports/${job.id}/load`);
      const done = await apiGetClient<ImportDetail>(`/imports/${job.id}`);
      const names = await apiGetClient<NewNames>(`/plants/${plantId}/new-names`).catch(() => null); // only a hint
      setState({ at: "loaded", job: done, newNames: names ? names.locations + names.defects : 0 });
      onLoaded(done);
    } catch (err) {
      setState({ at: "checked", job });
      alertProblem(err);
    } finally {
      onBusy?.(false);
    }
  }
  /** Not loaded, so nothing is lost; without this the same file couldn't be chosen again. */
  async function discard(job: ImportDetail) {
    await apiPost(`/imports/${job.id}/rollback`).catch(() => null);
    setState({ at: "choose" });
  }
  function alertProblem(err: unknown) {
    setLoadProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
  }

  if (state.at === "loaded") {
    const rows = Object.values(state.job.loaded_counts ?? {}).reduce((a, b) => a + b, 0);
    return (
      <p role="status" className="flex items-start gap-2.5 rounded-[12px] border border-success-border bg-success-bg px-4 py-3 type-body-sm text-success-fg">
        <CircleCheck aria-hidden size={18} strokeWidth={1.5} className="mt-px shrink-0" />
        <span>
          {state.job.number} added: {num(rows)} rows from <span className="font-mono">{state.job.file_name}</span>. You can undo it from MES data.
          {state.newNames > 0 && ` ${num(state.newNames)} ${state.newNames === 1 ? "name is" : "names are"} new: ask your plant admin to explain ${state.newNames === 1 ? "it" : "them"}.`}
        </span>
      </p>
    );
  }

  if (state.at === "checked" || state.at === "loading") {
    const { job } = state;
    const s = job.summary;
    if (job.status === "needs_match" || (state.at === "checked" && state.matching)) {
      return (
        <MatchColumns
          key={job.status}
          job={job}
          inline
          again={job.status !== "needs_match"}
          onAnswered={checked}
          onCancel={() => (job.status === "needs_match" ? void discard(job) : setState({ at: "checked", job }))}
        />
      );
    }
    if (job.status === "ready" && job.match && !job.match.confirmed) {
      return <ReadBack job={job} inline busy={state.at === "loading"} problem={loadProblem} onLoad={() => void load(job)} onChange={() => setState({ at: "checked", job, matching: true })} />;
    }
    if (job.status === "needs_answer") {
      return (
        <div className="flex flex-col gap-3">
          <FormatQuestions job={job} onAnswered={checked} />
          <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setState({ at: "choose" })}>
            Choose another file
          </button>
        </div>
      );
    }
    if (s.errors > 0) {
      const groups = groupIssues(job.issues).filter((g) => g.level === "error");
      return (
        <div className="flex flex-col gap-4">
          <p role="status" className="flex items-start gap-2.5 rounded-[12px] border border-danger-border bg-danger-bg px-4 py-3 type-body-sm text-danger-fg">
            <OctagonX aria-hidden size={18} strokeWidth={1.5} className="mt-px shrink-0" />
            <span>
              {num(s.errors)} {s.errors === 1 ? "row needs" : "rows need"} a fix in <span className="font-mono">{job.file_name}</span>. Nothing was added to the plant data.
            </span>
          </p>
          <ul className="flex flex-col">
            {groups.slice(0, 3).map((g) => {
              const [what, fix] = splitMessage(g.message, g.rows.length);
              return (
                <li key={g.key} className="flex flex-col gap-0.5 border-b border-subtle py-2.5 last:border-b-0">
                  <span className="type-body-sm font-medium text-fg-primary">{what}</span>
                  {fix && <span className="type-body-sm text-fg-secondary">{fix}</span>}
                  <span className="type-caption text-fg-muted tnum">{where(g)}</span>
                </li>
              );
            })}
          </ul>
          <div className="flex flex-wrap items-center gap-3">
            <button type="button" className={btn.primarySm} onClick={() => setState({ at: "choose" })}>
              <Upload aria-hidden size={16} strokeWidth={1.75} /> Upload the fixed file
            </button>
            {job.match && (
              <button type="button" className={btn.ghostSm} onClick={() => setState({ at: "checked", job, matching: true })}>
                Change columns
              </button>
            )}
            <button type="button" className={btn.ghostSm} onClick={() => download(job)}>
              <Download aria-hidden size={16} strokeWidth={1.75} /> All {num(job.issues.length)} problems (CSV)
            </button>
          </div>
        </div>
      );
    }
    return (
      <div className="flex flex-col gap-4">
        <p role="status" className="flex items-start gap-2.5 rounded-[12px] border border-success-border bg-success-bg px-4 py-3 type-body-sm text-success-fg">
          <CircleCheck aria-hidden size={18} strokeWidth={1.5} className="mt-px shrink-0" />
          <span>
            <span className="font-mono">{job.file_name}</span>: {num(s.rows_checked)} rows checked, no errors.
            {s.warnings > 0 ? ` ${num(s.warnings)} warnings load as they are.` : ""}
          </span>
        </p>
        <FormatAnswer job={job} />
        {loadProblem && (
          <p role="alert" className="flex items-center gap-2 type-body-sm text-danger-fg">
            <TriangleAlert aria-hidden size={15} className="shrink-0" /> {loadProblem}
          </p>
        )}
        <div className="flex flex-wrap items-center gap-3">
          <button type="button" className={btn.primarySm} disabled={state.at === "loading"} onClick={() => void load(job)}>
            {state.at === "loading" && <LoaderCircle aria-hidden size={16} className="animate-spin" />}
            {state.at === "loading" ? "Adding…" : "Add to plant data"}
          </button>
          <button type="button" className={btn.ghostSm} disabled={state.at === "loading"} onClick={() => setState({ at: "choose" })}>
            Choose another file
          </button>
        </div>
      </div>
    );
  }

  const checking = state.at === "checking";
  if (compact) {
    return (
      <div className="flex flex-col items-start gap-4" aria-busy={checking || undefined}>
        <button type="button" className={btn.primarySm} disabled={checking} onClick={() => input.current?.click()}>
          {checking && <LoaderCircle aria-hidden size={16} className="animate-spin" />}
          {checking ? "Checking every row…" : "Choose a file"}
        </button>
        <input ref={input} type="file" accept={ACCEPT} className="sr-only" tabIndex={-1} aria-hidden onChange={(e) => void send(e.target.files?.[0])} />
        {state.at === "choose" && state.problem && (
          <p role="alert" className="flex items-start gap-2 type-body-sm text-danger-fg">
            <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
            {state.problem}
          </p>
        )}
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-3">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setOver(false);
          void send(e.dataTransfer.files[0]);
        }}
        data-over={over || undefined}
        aria-busy={checking || undefined}
        aria-labelledby={`${id}-t`}
        className="flex flex-col items-center gap-3 rounded-[16px] border border-dashed border-strong bg-surface px-6 py-14 text-center duration-fast data-over:border-accent-fg data-over:bg-accent-subtle"
      >
        <span className="flex size-11 items-center justify-center rounded-full bg-sunken text-fg-secondary">
          {checking ? <LoaderCircle aria-hidden size={20} strokeWidth={1.5} className="animate-spin" /> : <Upload aria-hidden size={20} strokeWidth={1.5} />}
        </span>
        <p id={`${id}-t`} className="pt-h2 text-fg-primary">
          {checking ? `Checking ${state.file}…` : "Drop the MES export here"}
        </p>
        <p className="max-w-md type-body-sm text-fg-secondary">
          {checking ? "Every row is checked. A week's export takes a few seconds." : "Any export with a serial number and a time. The first time, you say what its columns hold."}
        </p>
        {!checking && (
          <button type="button" className={btn.primarySm} onClick={() => input.current?.click()}>
            Choose file
          </button>
        )}
        <input ref={input} type="file" accept={ACCEPT} className="sr-only" tabIndex={-1} aria-hidden onChange={(e) => void send(e.target.files?.[0])} />
        <p className="type-caption text-fg-muted">Excel or CSV · up to {num(maxMb)} MB</p>
      </div>
      {state.at === "choose" && state.problem && (
        <p role="alert" className="flex items-start gap-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          {state.problem}
        </p>
      )}
    </div>
  );
}

function download(job: ImportDetail) {
  const blob = new Blob([issuesCsv(job.issues)], { type: "text/csv" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${job.number}-problems.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}
