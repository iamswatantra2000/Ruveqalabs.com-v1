"use client";

import Link from "next/link";
import { useState, type ReactNode } from "react";

import { num } from "./format";
import { FIELD, FieldSelect } from "./field-select";
import { btn, FlowHeader, Problem, Spin } from "@/features/ncr/flow-ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ColumnField, type ImportDetail, type MatchColumn, type MatchSheet } from "@/lib/api/types";
import { dateTime } from "@/lib/plant-time";

const REPEATS: ColumnField[] = ["measurement", "lot", "ignore"]; // the others belong to one column
const MANY = 5; // with more columns left than this, offer to leave the rest out
const ROW = "grid gap-x-6 gap-y-2 @3xl:grid-cols-[180px_minmax(0,240px)_minmax(0,1fr)] @3xl:items-center";

/** A step of an import for a file we haven't seen: the sentence and its actions. On the import's
 *  page it is the page header; inside Raise an NCR it is a small heading with the buttons below. */
function Frame({ job, inline, lead, rest, actions, children }: { job: ImportDetail; inline?: boolean; lead: string; rest?: string; actions: ReactNode; children: ReactNode }) {
  if (inline) {
    return (
      <div className="@container flex flex-col gap-5">
        <h3 className="fl-h3 text-fg-primary">
          {lead} {rest && <span className="inline-block text-fg-muted">{rest}</span>}
        </h3>
        {children}
        <div className="flex flex-wrap items-center gap-3">{actions}</div>
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-10">
      <FlowHeader crumbs={[{ label: "MES data", href: "/imports" }, { label: "Add a file" }]} eyebrow={`${job.file_name} · ${job.plant_code}`} lead={lead} rest={rest}>
        {actions}
      </FlowHeader>
      <div className="@container pt-rise pt-rise-2 flex flex-col gap-6">{children}</div>
    </div>
  );
}

const said = (c: MatchColumn) => (c.field === "measurement" ? `${c.name}${c.unit ? ` (${c.unit})` : ""}` : c.field ? FIELD[c.field] : undefined);

/** What one row of a sheet stands for, and the column that says which one. */
const ROWS = {
  serial: { label: "One part", lead: "Which column is the serial number?" },
  made_lot: { label: "A lot of pieces", lead: "Which column is the lot number?" },
  tool_in: { label: "A tool change", lead: "Which column is the tool put in?" },
} as const;
type RowKind = keyof typeof ROWS;
const KINDS = Object.keys(ROWS) as RowKind[];

const count = (n: number, word: string) => `${num(n)} ${word}${n === 1 ? "" : "s"}`;
/** "5 lots, 25,000 pieces": what loading the file adds. */
const adds = (m: { parts: number; lots: number; pieces: number; changes: number }) =>
  [m.parts > 0 && count(m.parts, "part"), m.lots > 0 && `${count(m.lots, "lot")}, ${count(m.pieces, "piece")}`, m.changes > 0 && count(m.changes, "tool change")].filter(Boolean).join(" and ") || "0 parts";

const missing = (c: MatchColumn) => !c.field || (c.field === "measurement" && !c.name?.trim());

/** Say what the columns of an unseen file hold (Figma "Match your columns" 1, 2, 3, 6 and 7). Only
 *  what isn't clear is asked; `again` opens every sheet to change an answer. */
export function MatchColumns({ job, inline, again, waiting, onAnswered, onCancel }: { job: ImportDetail; inline?: boolean; again?: boolean; waiting?: boolean; onAnswered: (job: ImportDetail) => void | Promise<void>; onCancel: () => void }) {
  const match = job.match;
  const [sheets, setSheets] = useState<MatchSheet[]>(match?.sheets ?? []);
  // The sheets to go through: in a layout we know, only those with something new.
  const [steps] = useState(() => {
    const all = (match?.sheets ?? []).map((_, i) => i);
    const open = all.filter((i) => !match?.sheets[i]?.skip && match?.sheets[i]?.columns.some((c) => c.asked));
    return again || !match?.layout_id || open.length === 0 ? all : open;
  });
  const [at, setAt] = useState(0);
  const [sending, setBusy] = useState(false);
  const busy = sending || Boolean(waiting);
  const [problem, setProblem] = useState<string | null>(null);
  const index = steps[at] ?? 0;
  const sheet = sheets[index];
  // Asked once, a column stays in its place while it is answered.
  const [open, setOpen] = useState<Set<string>>(() => new Set((match?.sheets ?? []).flatMap((s, i) => s.columns.filter((c) => c.asked || !c.field).map((c) => `${i}|${c.key}`))));
  const [rowKind, setRowKind] = useState<RowKind>("serial");
  const [named, setNamed] = useState<string | null>(null); // the serial column picked on its own screen
  if (!match || !sheet) return null;

  const many = sheets.length > 1;
  const last = at === steps.length - 1;
  const isOpen = (c: MatchColumn) => open.has(`${index}|${c.key}`);

  function change(key: string, patch: Partial<MatchColumn>) {
    const loses = patch.field && !REPEATS.includes(patch.field) ? sheet?.columns.find((c) => c.field === patch.field && c.key !== key) : undefined;
    setSheets((all) =>
      all.map((s, i) =>
        i !== index ? s : { ...s, skip: false, columns: s.columns.map((c) => (c.key === key ? { ...c, ...patch } : c.key === loses?.key ? { ...c, field: null } : c)) },
      ),
    );
    setOpen((o) => new Set([...o, `${index}|${key}`, ...(loses ? [`${index}|${loses.key}`] : [])]));
    setProblem(null);
  }

  async function next(skip: boolean) {
    const now = sheets.map((s, i) => (i === index ? { ...s, skip } : s));
    setSheets(now);
    setProblem(null);
    setNamed(null);
    if (!last) {
      setAt(at + 1);
      return;
    }
    setBusy(true);
    try {
      const body = {
        sheets: now.map((s) => ({
          name: s.name,
          skip: s.skip,
          columns: s.skip ? [] : s.columns.filter((c) => c.field).map(({ key, field, name, unit }) => ({ key, field, name, unit })),
        })),
      };
      await onAnswered(await apiPost<ImportDetail>(`/imports/${job.id}/columns`, body));
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }

  const back = (
    <>
      {at > 0 ? (
        <button type="button" className={btn.ghost} disabled={busy} onClick={() => setAt(at - 1)}>
          Back
        </button>
      ) : (
        <button type="button" className={btn.ghost} disabled={busy} onClick={onCancel}>
          Cancel
        </button>
      )}
      {many && (
        <button type="button" className={btn.ghost} disabled={busy} onClick={() => void next(true)}>
          Skip this sheet
        </button>
      )}
    </>
  );
  const place = many ? `Sheet ${index + 1} of ${sheets.length}.` : "";

  if (!sheet.columns.some((c) => KINDS.some((k) => k === c.field))) {
    const choices = sheet.columns.filter((c) => c.field !== "time" && c.field !== "time_start" && c.field !== "clock").sort((a, b) => b.distinct - a.distinct);
    return (
      <Frame
        job={job}
        inline={inline}
        lead={ROWS[rowKind].lead}
        rest={many ? `${sheet.name}.` : undefined}
        actions={
          <>
            {back}
            <button type="button" className={btn.primary} disabled={!named} onClick={() => named && change(named, { field: rowKind, name: null, unit: null })}>
              Continue
            </button>
          </>
        }
      >
        <Problem text={problem} />
        <div role="radiogroup" aria-label="What each row is" className="flex flex-wrap items-center gap-x-7 gap-y-1">
          <span className="type-body-sm text-fg-secondary">Each row is</span>
          {KINDS.map((k) => (
            <label key={k} className="flex min-h-11 cursor-pointer items-center gap-3 type-body-sm text-fg-primary">
              <input type="radio" name={`${job.id}-row`} checked={rowKind === k} onChange={() => setRowKind(k)} className="size-5 accent-accent-bg" />
              {ROWS[k].label}
            </label>
          ))}
        </div>
        <fieldset className="qi-card fl-list">
          <legend className="sr-only">Columns, with how many different values each has</legend>
          {choices.map((c) => (
            <label key={c.key} className="block cursor-pointer px-6 py-4 duration-fast hover:bg-sunken has-checked:bg-accent-subtle">
              <span className={ROW}>
                <span className="flex items-center gap-3">
                  <input type="radio" name={`${job.id}-serial`} checked={named === c.key} onChange={() => setNamed(c.key)} className="size-5 shrink-0 accent-accent-bg" />
                  <span className="truncate font-mono type-body-sm text-fg-primary">{c.header}</span>
                </span>
                <span className="truncate type-body-sm text-fg-secondary">{c.samples.join(", ")}</span>
                <span className="type-body-sm text-fg-secondary tnum">
                  {num(c.distinct)} different {c.distinct === 1 ? "value" : "values"} in {num(sheet.rows)} rows
                </span>
              </span>
            </label>
          ))}
        </fieldset>
        <p className="type-body-sm text-fg-secondary">
          No part or lot numbers in this file?{" "}
          {inline ? (
            "Cancel, then type the lots instead."
          ) : (
            <Link href="/ncrs/new" className="font-medium text-accent-fg hover:underline">
              Type the lots instead
            </Link>
          )}
        </p>
      </Frame>
    );
  }

  const ask = sheet.columns.filter(isOpen);
  const known = sheet.columns.filter((c) => !isOpen(c));
  const left = ask.filter(missing);
  const has = (f: ColumnField) => sheet.columns.some((c) => c.field === f);
  const need = !has("time") && !(has("tool_in") && has("time_start")) ? "No column is the time yet. Without it, parts can't be traced." : has("made_lot") && !has("qty") ? "No column is the number of pieces yet. Without it, the suspect quantity can't be counted." : null;
  const inLayout = Boolean(match.layout_id) && !again && ask.length > 0 && known.length > 0;
  const used = new Map(sheet.columns.filter((c) => c.field && !REPEATS.includes(c.field)).map((c) => [c.field as ColumnField, c.header]));
  const clock = sheet.columns.some((c) => c.clock);

  const lead = inLayout ? (ask.length === 1 ? "One column is new." : `${num(ask.length)} columns are new.`) : many ? `What does “${sheet.name}” hold?` : "What do these columns hold?";
  const rest = inLayout ? `The rest match ${match.layout_name}.` : many ? place : left.length ? `${num(left.length)} ${left.length === 1 ? "needs" : "need"} your answer.` : undefined;

  return (
    <Frame
      job={job}
      inline={inline}
      lead={lead}
      rest={rest}
      actions={
        <>
          {back}
          <button type="button" className={btn.primary} disabled={busy || left.length > 0 || need !== null} onClick={() => void next(false)}>
            <Spin on={busy} /> {busy ? "Checking…" : last ? "Continue" : "Next sheet"}
          </button>
        </>
      }
    >
      <Problem text={problem} />
      {ask.length > 0 && (
        <section aria-label="Needs your answer" className="flex flex-col gap-3">
          {!inLayout && <h2 className="pt-eyebrow text-fg-muted">Needs your answer</h2>}
          <div className="qi-card flex flex-col gap-4 p-6">
            <div aria-hidden className={`${ROW} hidden type-caption text-fg-muted @3xl:grid`}>
              <span>Column in your file</span>
              <span>First values</span>
              <span>What it holds</span>
            </div>
            {ask.map((c) => (
              <div key={c.key} className={ROW}>
                <span className="truncate font-mono type-body-sm text-fg-primary" title={c.header}>
                  {c.header}
                </span>
                <span className="truncate type-body-sm text-fg-secondary">{c.samples.join(", ")}</span>
                <div className="flex flex-wrap gap-2.5">
                  <div className="min-w-48 flex-1 @3xl:max-w-60">
                    <FieldSelect header={c.header} value={c.field} used={without(used, c)} clock={clock} onPick={(field) => change(c.key, { field, name: field === "measurement" ? c.name : null, unit: field === "measurement" ? c.unit : null })} />
                  </div>
                  {c.field === "measurement" && (
                    <>
                      <input aria-label={`What ${c.header} measures`} placeholder="Melt temperature" maxLength={60} value={c.name ?? ""} onChange={(e) => change(c.key, { name: e.target.value })} className="pt-field w-auto! min-w-40 flex-1 type-body-sm" />
                      <input aria-label={`Unit of ${c.header}`} placeholder="Unit" maxLength={20} value={c.unit ?? ""} onChange={(e) => change(c.key, { unit: e.target.value })} className="pt-field w-22! type-body-sm" />
                    </>
                  )}
                </div>
              </div>
            ))}
            {left.length > MANY && (
              <button
                type="button"
                className="self-start type-body-sm font-medium text-accent-fg hover:underline"
                onClick={() => setSheets((all) => all.map((s, i) => (i !== index ? s : { ...s, columns: s.columns.map((c) => (c.field ? c : { ...c, field: "ignore" })) })))}
              >
                Leave the other {num(left.filter((c) => !c.field).length)} out
              </button>
            )}
          </div>
        </section>
      )}
      {need && left.length === 0 && (
        <p role="status" className="type-body-sm text-warning-fg">
          {need}
        </p>
      )}
      {!inLayout && known.length > 0 && (
        <section aria-label="Already matched" className="flex flex-col gap-3">
          <h2 className="pt-eyebrow text-fg-muted">Already matched</h2>
          <div className="qi-card fl-list">
            {known.map((c) => (
              <div key={c.key} className={`${ROW} px-6 py-1.5`}>
                <span className="truncate font-mono type-body-sm text-fg-primary" title={c.header}>
                  {c.header}
                </span>
                <span className="truncate type-body-sm text-fg-secondary">{c.samples.join(", ")}</span>
                <FieldSelect plain header={c.header} value={c.field} text={said(c)} used={without(used, c)} clock={clock} onPick={(field) => field !== c.field && change(c.key, { field, name: null, unit: null })} />
              </div>
            ))}
          </div>
        </section>
      )}
    </Frame>
  );
}

function without(used: Map<ColumnField, string>, c: MatchColumn): Map<ColumnField, string> {
  return new Map([...used].filter(([f]) => f !== c.field));
}

/** One real row as it will be stored, before a layout's first load (Figma "4 Read back"). */
export function ReadBack({ job, inline, busy, problem, onLoad, onChange, onNotes }: { job: ImportDetail; inline?: boolean; busy: boolean; problem?: string | null; onLoad: () => void; onChange: () => void; onNotes?: () => void }) {
  const [failed, setFailed] = useState(false);
  const match = job.match;
  if (!match) return null;
  const shown = match.preview.flatMap((p) => {
    const row = p.rows.find((r) => r.kind === (failed ? "failed" : "first")) ?? (failed ? undefined : p.rows[0]);
    return row ? [{ sheet: p.sheet, ...row }] : [];
  });
  const hasFailed = match.preview.some((p) => p.rows.length > 1);
  const one = shown.length === 1 ? shown[0] : undefined;
  return (
    <Frame
      job={job}
      inline={inline}
      lead={shown.length > 1 ? "Are these rows right?" : "Is this row right?"}
      rest={one ? `Row ${num(one.row)} of your file.` : undefined}
      actions={
        <>
          <button type="button" className={btn.ghost} disabled={busy} onClick={onChange}>
            Change columns
          </button>
          <button type="button" className={btn.primary} disabled={busy} onClick={onLoad}>
            <Spin on={busy} /> {busy ? "Adding…" : `Add ${adds(match)}`}
          </button>
        </>
      }
    >
      <Problem text={problem ?? null} />
      {shown.map((r) => (
        <section key={r.sheet} aria-label={`${r.sheet}, row ${r.row}`} className="flex flex-col gap-3">
          {shown.length > 1 && (
            <h2 className="pt-eyebrow text-fg-muted">
              {r.sheet} · row {num(r.row)}
            </h2>
          )}
          <dl className="qi-card fl-list">
            {r.facts.map((f) => (
              <div key={f.label} className="grid grid-cols-[minmax(0,180px)_minmax(0,1fr)] gap-6 px-6 py-3.5 type-body-sm">
                <dt className="text-fg-secondary">{f.label}</dt>
                <dd className="font-medium break-words text-fg-primary tnum">{f.at ? `${dateTime(f.at, job.time_zone)} · plant time` : f.value}</dd>
              </div>
            ))}
          </dl>
        </section>
      ))}
      {(hasFailed || (onNotes && job.summary.warnings > 0)) && (
        <div className="flex flex-wrap gap-6">
          {hasFailed && (
            <button type="button" className="type-body-sm font-medium text-accent-fg hover:underline" onClick={() => setFailed(!failed)}>
              {failed ? "Show the first row" : "Show a row that failed"}
            </button>
          )}
          {onNotes && job.summary.warnings > 0 && (
            <button type="button" className="type-body-sm font-medium text-accent-fg hover:underline" onClick={onNotes}>
              See {num(job.summary.warnings)} {job.summary.warnings === 1 ? "warning" : "warnings"}
            </button>
          )}
        </div>
      )}
    </Frame>
  );
}
