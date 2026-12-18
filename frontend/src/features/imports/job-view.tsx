"use client";

import { ArrowRight, CircleCheck, Download, LoaderCircle, OctagonX, TriangleAlert, Undo2, Upload } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";

import { TABLE_LABEL, dayTime, fileSize, groupIssues, issuesCsv, num, splitMessage, where } from "./format";
import { FormatAnswer, FormatQuestions } from "./format-questions";
import { ImportStatusChip } from "./import-status";
import { LayoutSaved } from "./layout-saved";
import { MatchColumns, ReadBack } from "./match-columns";
import { Stepper } from "./stepper";
import { buttonClass } from "@/components/ui/button";
import { Crumbs } from "@/features/ncr/flow-ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ImportDetail, type NewNames } from "@/lib/api/types";

const primary = buttonClass("primary");
const secondary = buttonClass("secondary");

/** S06 steps 2–4 for one import job (Figma 10:892 Map, 12:879 Validate, 12:1100 Done). A file
 *  we haven't seen is matched and read back first (Figma page "Match your columns"). */
export function JobView({ job, canImport, names, isAdmin }: { job: ImportDetail; canImport: boolean; names: NewNames | null; isAdmin: boolean }) {
  const router = useRouter();
  const [busy, setBusy] = useState<"load" | "rollback" | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [refreshing, refresh] = useTransition(); // the page is fetching the new state
  const [matching, setMatching] = useState(false);
  const [details, setDetails] = useState(false); // the full check, or the full import, was asked for
  const [justLoaded, setJustLoaded] = useState(false);
  const loaded = job.status === "loaded";
  const closed = job.status === "rolled_back" || job.status === "discarded";

  async function act(action: "load" | "rollback") {
    if (action === "rollback" && loaded && !window.confirm(`Undo ${job.number}? Its ${num(total(job.loaded_counts))} rows are removed from the plant data.`)) return;
    setBusy(action);
    setProblem(null);
    try {
      await apiPost(`/imports/${job.id}/${action}`);
      if (action === "rollback" && !loaded) router.push("/imports");
      else {
        if (action === "load") {
          setJustLoaded(true);
          setDetails(false);
        }
        refresh(() => router.refresh());
      }
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(null);
    }
  }

  const firstTime = job.match !== null && !job.match.confirmed;
  if (canImport && (job.status === "needs_match" || (matching && !loaded && !closed))) {
    return (
      <MatchColumns
        key={job.status}
        job={job}
        again={job.status !== "needs_match"}
        waiting={refreshing || busy !== null}
        onAnswered={() => {
          setMatching(false);
          setDetails(false);
          setProblem(null);
          refresh(() => router.refresh());
        }}
        onCancel={() => (job.status === "needs_match" ? void act("rollback") : setMatching(false))}
      />
    );
  }
  if (canImport && firstTime && job.status === "ready" && !details) {
    return <ReadBack job={job} busy={busy === "load" || refreshing} problem={problem} onLoad={() => void act("load")} onChange={() => setMatching(true)} onNotes={() => setDetails(true)} />;
  }
  if (loaded && firstTime && justLoaded && !details) {
    return <LayoutSaved job={job} names={names} isAdmin={isAdmin} onDetails={() => setDetails(true)} />;
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <Crumbs items={[{ label: "MES data", href: "/imports" }, { label: job.number }]} />
          <h1 className="mt-3 fl-h1 text-fg-primary">{loaded ? "Import complete" : closed ? job.number : "Check the file"}</h1>
          <p className="mt-1 type-body-sm text-fg-secondary">
            <span className="font-mono">{job.file_name}</span> · {fileSize(job.file_size)} · {job.plant_code} · uploaded {dayTime(job.created_at, job.time_zone)}
          </p>
        </div>
        <ImportStatusChip status={job.status} />
      </div>
      {!closed && <Stepper current={loaded ? 3 : 2} />}
      {problem && (
        <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          {problem}
        </p>
      )}
      {loaded ? (
        <Done job={job} names={names} isAdmin={isAdmin} busy={busy} canImport={canImport} onUndo={() => void act("rollback")} />
      ) : closed ? (
        <Closed job={job} />
      ) : (
        <Validate
          job={job}
          busy={busy}
          canImport={canImport}
          onLoad={() => void act("load")}
          onDiscard={() => void act("rollback")}
          onAnswered={() => router.refresh()}
          onColumns={job.match ? () => setMatching(true) : undefined}
        />
      )}
    </div>
  );
}

function total(counts: Record<string, number> | null): number {
  return Object.values(counts ?? {}).reduce((a, b) => a + b, 0);
}

/* ---- Map: read-only for now (the template does the mapping) ------------------------------ */

function MapCard({ job }: { job: ImportDetail }) {
  return (
    <section aria-labelledby="map" className="flex flex-col gap-3 app-card p-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="map" className="type-title-3 text-fg-primary">
          Map
        </h2>
        <p className="type-caption text-fg-muted">
          Template <span className="font-mono">{job.template}</span> applied
        </p>
      </div>
      <ul className="flex flex-col">
        {job.sheets.map((s) => (
          <li key={s.name} className="flex flex-wrap items-center gap-x-3 gap-y-1 border-b border-subtle py-2 last:border-b-0">
            <span className="min-w-28 font-mono type-body-sm text-fg-primary">{s.name}</span>
            <ArrowRight aria-hidden size={14} className="text-fg-muted" />
            <span className="type-body-sm text-fg-primary">{s.label}</span>
            <span className="ml-auto type-body-sm text-fg-secondary tnum">
              {num(s.rows)} rows{s.header_row > 1 ? ` · header on row ${s.header_row}` : ""}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

/* ---- Validate ------------------------------------------------------------------------------ */

function Validate({
  job,
  busy,
  canImport,
  onLoad,
  onDiscard,
  onAnswered,
  onColumns,
}: {
  job: ImportDetail;
  busy: string | null;
  canImport: boolean;
  onLoad: () => void;
  onDiscard: () => void;
  onAnswered: () => void;
  onColumns?: () => void;
}) {
  const [changing, setChanging] = useState(false);
  const s = job.summary;
  const groups = groupIssues(job.issues);
  const errors = s.errors > 0;

  function download() {
    const blob = new Blob([issuesCsv(job.issues)], { type: "text/csv" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${job.number}-issues.csv`;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  const discard = (
    <button type="button" onClick={onDiscard} disabled={Boolean(busy)} className={secondary}>
      Discard
    </button>
  );

  if (job.status === "needs_match") {
    return <p className="app-card p-4 type-body-sm text-fg-secondary">Waiting for the person who uploads plant data to say what this file&apos;s columns hold.</p>;
  }

  // Until the answer is in, the counts would be about half a check, so only the question shows.
  if (job.status === "needs_answer" || changing) {
    if (!canImport) return <p className="app-card p-4 type-body-sm text-fg-secondary">Waiting for the person who uploads plant data to say how this file writes its dates and numbers.</p>;
    return (
      <>
        <FormatQuestions
          job={job}
          onAnswered={() => {
            setChanging(false);
            onAnswered();
          }}
          onCancel={changing ? () => setChanging(false) : undefined}
        />
        {!changing && <div className="flex justify-end">{discard}</div>}
      </>
    );
  }

  return (
    <>
      <FormatAnswer job={job} onChange={canImport ? () => setChanging(true) : undefined} />
      <div className="grid gap-3 sm:grid-cols-3">
        <Tile label="Ready to load" value={s.ready} tone="success" />
        <Tile label="Warnings" value={s.warnings} tone="warning" note="Loaded as they are" />
        <Tile label="Errors" value={s.errors} tone="danger" note={errors ? "Fix these to load" : undefined} />
      </div>

      {errors ? (
        <p role="status" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          <span>
            {num(s.errors)} {s.errors === 1 ? "row needs" : "rows need"} a fix before anything loads. Fix them in the workbook and upload it again;
            nothing has been saved to the plant data yet.
          </span>
        </p>
      ) : (
        <p role="status" className="flex items-start gap-2 rounded-input border border-success-border bg-success-bg px-3 py-2 type-body-sm text-success-fg">
          <CircleCheck aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          <span>
            {num(s.rows_checked)} rows checked, no errors.{s.warnings > 0 ? ` ${num(s.warnings)} warnings load as they are.` : ""}
          </span>
        </p>
      )}

      <div className="grid gap-5 lg:grid-cols-[1fr_340px]">
        <section aria-labelledby="fix" className="flex flex-col gap-3 app-card p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 id="fix" className="type-title-3 text-fg-primary">
              {groups.length ? "What to fix" : "Nothing to fix"}
            </h2>
            {job.issues.length > 0 && (
              <button type="button" onClick={download} className="flex items-center gap-1.5 type-body-sm font-medium text-accent-fg hover:underline">
                <Download aria-hidden size={14} />
                Download the list (CSV)
              </button>
            )}
          </div>
          {groups.length > 0 && (
            <ul className="flex flex-col">
              {groups.map((g) => {
                const [what, fix] = splitMessage(g.message, g.rows.length);
                const Icon = g.level === "error" ? OctagonX : g.level === "warning" ? TriangleAlert : CircleCheck;
                const color = g.level === "error" ? "text-danger-fg" : g.level === "warning" ? "text-warning-fg" : "text-info-fg";
                return (
                  <li key={g.key} className="flex gap-3 border-b border-subtle py-3 last:border-b-0">
                    <Icon aria-label={g.level} size={16} strokeWidth={1.5} className={`mt-0.5 shrink-0 ${color}`} />
                    <div className="flex min-w-0 flex-col gap-0.5">
                      <p className="type-body-sm font-medium text-fg-primary">{what}</p>
                      {fix && <p className="type-body-sm text-fg-secondary">{fix}</p>}
                      <p className="type-caption text-fg-muted tnum">
                        {where(g)}
                        {g.column ? ` · ${g.column}` : ""}
                        {g.sameValue && g.value !== null && g.value !== "" ? ` · “${String(g.value)}”` : ""}
                      </p>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
          {job.issues_shown < s.errors + s.warnings && (
            <p className="type-caption text-fg-muted">
              Showing the first {num(job.issues_shown)} issues. The CSV has the same list.
            </p>
          )}
        </section>

        <div className="flex flex-col gap-3">
          <section aria-labelledby="by-table" className="flex flex-col gap-2 app-card p-4">
            <h2 id="by-table" className="type-label text-fg-muted">
              By sheet
            </h2>
            <ul className="flex flex-col">
              {job.sheets.map((sh) => {
                const c = s.by_sheet[sh.name];
                return (
                  <li key={sh.name} className="flex items-baseline justify-between gap-3 border-b border-subtle py-2 last:border-b-0">
                    <span className="type-body-sm text-fg-primary">{sh.label}</span>
                    <span className="type-body-sm text-fg-secondary tnum">
                      {num(c?.rows ?? sh.rows)}
                      {c?.errors ? <span className="text-danger-fg"> · {num(c.errors)} err</span> : null}
                      {c?.warnings ? <span className="text-warning-fg"> · {num(c.warnings)} warn</span> : null}
                    </span>
                  </li>
                );
              })}
            </ul>
          </section>
          <MapCard job={job} />
        </div>
      </div>

      {canImport && (
        <div className="sticky bottom-0 flex flex-wrap items-center justify-end gap-3 border-t border-subtle bg-canvas py-3">
          {discard}
          {onColumns && (
            <button type="button" onClick={onColumns} disabled={Boolean(busy)} className={secondary}>
              Change columns
            </button>
          )}
          {errors ? (
            <Link href="/imports" className={secondary}>
              <Upload aria-hidden size={16} />
              Upload fixed file
            </Link>
          ) : null}
          <button type="button" onClick={onLoad} disabled={errors || Boolean(busy)} className={primary} title={errors ? "Fix the errors first" : undefined}>
            {busy === "load" && <LoaderCircle aria-hidden size={16} className="animate-spin" />}
            {busy === "load" ? "Loading…" : `Load ${num(s.ready)} rows`}
          </button>
        </div>
      )}
    </>
  );
}

function Tile({ label, value, tone, note }: { label: string; value: number; tone: "success" | "warning" | "danger"; note?: string }) {
  const color = { success: "text-success-fg", warning: "text-warning-fg", danger: "text-danger-fg" }[tone];
  return (
    <div className="flex flex-col gap-1 app-card p-4">
      <p className="type-label text-fg-muted">{label}</p>
      <p className={`type-title-1 tnum ${value ? color : "text-fg-primary"}`}>{num(value)}</p>
      {note && <p className="type-caption text-fg-muted">{note}</p>}
    </div>
  );
}

/* ---- Done ---------------------------------------------------------------------------------- */

/** Names in the plant's data nobody has explained yet (ADR-015). Only an admin can explain them. */
function NewNamesCard({ job, names, isAdmin }: { job: ImportDetail; names: NewNames; isAdmin: boolean }) {
  const found = [names.locations ? `${num(names.locations)} location${names.locations === 1 ? "" : "s"}` : "", names.defects ? `${num(names.defects)} defect code${names.defects === 1 ? "" : "s"}` : ""].filter(Boolean).join(" and ");
  const at = `/plant-settings/${job.plant_id}`;
  return (
    <section className="flex flex-col gap-3 app-card p-4">
      <h2 className="type-label text-fg-muted">New names</h2>
      <p className="type-body-sm text-fg-secondary">
        Your data has {found} we haven&apos;t seen before.{!isAdmin && " Ask your plant admin to explain them."}
      </p>
      {isAdmin && (
        <Link href={names.locations && names.defects ? at : `${at}/${names.locations ? "locations" : "defects"}`} className={secondary + " self-start"}>
          Say what they mean
        </Link>
      )}
    </section>
  );
}

function Done({ job, names, isAdmin, busy, canImport, onUndo }: { job: ImportDetail; names: NewNames | null; isAdmin: boolean; busy: string | null; canImport: boolean; onUndo: () => void }) {
  const order = Object.keys(TABLE_LABEL);
  const counts = Object.entries(job.loaded_counts ?? {}).sort(([a], [b]) => order.indexOf(a) - order.indexOf(b));
  return (
    <div className="grid gap-5 lg:grid-cols-[1fr_340px]">
      <section aria-labelledby="loaded" className="flex flex-col gap-3 app-card p-4">
        <div className="flex items-center gap-2">
          <CircleCheck aria-hidden size={20} strokeWidth={1.5} className="text-success-fg" />
          <h2 id="loaded" className="type-title-3 text-fg-primary">
            {num(total(job.loaded_counts))} rows loaded{job.loaded_at ? ` · ${dayTime(job.loaded_at, job.time_zone)}` : ""}
          </h2>
        </div>
        <ul className="flex flex-col">
          {counts.map(([table, n]) => (
            <li key={table} className="flex items-baseline justify-between gap-3 border-b border-subtle py-2 last:border-b-0">
              <span className="type-body-sm text-fg-primary">{TABLE_LABEL[table] ?? table}</span>
              <span className="type-body-sm font-medium text-fg-primary tnum">{num(n)}</span>
            </li>
          ))}
        </ul>
        {job.summary.warnings > 0 && (
          <p className="type-caption text-fg-muted">{num(job.summary.warnings)} rows loaded with warnings; their notes stay on this import.</p>
        )}
      </section>
      <div className="flex flex-col gap-3">
        <section className="flex flex-col gap-3 app-card p-4">
          <h2 className="type-label text-fg-muted">Next</h2>
          <p className="type-body-sm text-fg-secondary">The plant data is ready. Raise an NCR and the investigation uses these rows as evidence.</p>
          <Link href="/ncrs" className={primary + " self-start"}>
            Raise an NCR
            <ArrowRight aria-hidden size={16} />
          </Link>
        </section>
        {names && names.locations + names.defects > 0 && <NewNamesCard job={job} names={names} isAdmin={isAdmin} />}
        {canImport && (
          <button type="button" onClick={onUndo} disabled={Boolean(busy)} className={secondary + " self-start"}>
            {busy === "rollback" ? <LoaderCircle aria-hidden size={16} className="animate-spin" /> : <Undo2 aria-hidden size={16} />}
            Undo this import
          </button>
        )}
      </div>
    </div>
  );
}

function Closed({ job }: { job: ImportDetail }) {
  const when = job.rolled_back_at ? dayTime(job.rolled_back_at, job.time_zone) : null;
  return (
    <section className="flex flex-col gap-3 app-card p-4">
      <p className="type-body-sm text-fg-secondary">
        {job.status === "rolled_back"
          ? `This import was undone${when ? ` on ${when}` : ""}. Its rows were removed from the plant data.`
          : `This import was discarded${when ? ` on ${when}` : ""} before loading.`}{" "}
        The file stays on record; upload it again to start over.
      </p>
      <Link href="/imports" className={secondary + " self-start"}>
        Back to imports
      </Link>
    </section>
  );
}
