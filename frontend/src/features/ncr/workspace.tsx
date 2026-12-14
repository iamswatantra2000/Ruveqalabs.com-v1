"use client";

import {
  Check,
  CircleCheck,
  LoaderCircle,
  OctagonX,
  ShieldCheck,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { StatusChip } from "./status-chip";
import { ActClose, Approve, FindCause, Write8D } from "@/features/eightd/stages";
import {
  dayTime,
  defectName,
  ghost,
  num,
  primary,
  secondary,
  time,
} from "./ui";
import { apiPost } from "@/lib/api/client";
import {
  ApiError,
  type ContainmentTask,
  type NcrDetail,
  type SuspectRange,
  type Trace,
} from "@/lib/api/types";

const STEPS = [
  "Contain",
  "Find cause",
  "Write 8D",
  "Approve",
  "Act and close",
] as const;
const POLL_MS = 5000;

type Props = {
  ncr: NcrDetail;
  trace: Trace | null;
  canBlock: boolean;
  canTick: boolean;
  canInvestigate: boolean;
  canApprove: boolean;
  meId: string;
  view: number | null;
};

const CURRENT: Record<string, number> = { draft: 0, investigating: 0, contained: 1, drafting: 2, in_review: 3, approved: 4, closed: 5 };

/** NCR workspace (Figma 4:2): header, the 5-step bar, and step 1 Contain. Later steps arrive
 *  with their slices. */
export function Workspace({ ncr, trace, canBlock, canTick, canInvestigate, canApprove, meId, view }: Props) {
  const current = CURRENT[ncr.status] ?? 0;
  const shown = view !== null && view <= Math.min(current, 4) ? view : Math.min(current, 4);
  const subtitle = [
    ncr.complaint_ref && `Customer complaint ${ncr.complaint_ref}`,
    ncr.customer,
    ncr.returned
      ? `${num(ncr.returned)} part${ncr.returned === 1 ? "" : "s"} affected`
      : null,
    ncr.defect_code && `${ncr.defect_code} ${defectName(ncr.defect_code)}`,
  ].filter(Boolean);
  return (
    <div className="flex flex-col gap-7">
      <div className="flex flex-col gap-2">
        <nav aria-label="Breadcrumb" className="type-body-sm text-fg-muted">
          <Link href="/ncrs" className="hover:text-fg-primary hover:underline">
            ← All NCRs
          </Link>
        </nav>
        <div className="flex items-center gap-2">
          <span className="type-id text-fg-secondary">{ncr.number}</span>
          <StatusChip status={ncr.status} />
        </div>
        <h1 className="font-display text-[26px] leading-9 font-semibold tracking-[-0.02em] text-fg-primary">
          {ncr.title}
          {ncr.line ? ` · ${ncr.line}` : ""}
        </h1>
        <p className="type-body-sm text-fg-secondary">{subtitle.join(" · ")}</p>
      </div>
      <Steps current={current} shown={shown} />
      {shown === 1 ? (
        <FindCause ncr={ncr} canAct={canInvestigate} />
      ) : shown === 2 ? (
        <Write8D ncr={ncr} canAct={canInvestigate} />
      ) : shown === 3 ? (
        <Approve ncr={ncr} canApprove={canApprove} meId={meId} />
      ) : shown === 4 ? (
        <ActClose ncr={ncr} canAct={canInvestigate || canApprove} canApprove={canApprove} />
      ) : ncr.status === "draft" ? (
        <Draft ncr={ncr} />
      ) : ncr.containment ? (
        <Contained ncr={ncr} range={ncr.containment} canTick={canTick} />
      ) : (
        <Contain ncr={ncr} trace={trace} canBlock={canBlock} />
      )}
    </div>
  );
}

/** Stage nav v2 (Figma 21:1272): a 3 px bar per stage, number or check, label and state. */
function Steps({ current, shown }: { current: number; shown: number }) {
  const pathname = usePathname();
  return (
    <ol aria-label="Investigation steps" className="grid grid-cols-5 gap-3">
      {STEPS.map((label, i) => {
        const done = i < current;
        const active = i === current;
        const reachable = i <= current;
        const Wrap = ({ children }: { children: React.ReactNode }) =>
          reachable ? (
            <Link href={i === Math.min(current, 4) ? pathname : `${pathname}?step=${i}`} scroll={false} className={`flex flex-col gap-2.5 rounded-input outline-offset-4 ${i === shown ? "" : "opacity-80 hover:opacity-100"}`}>
              {children}
            </Link>
          ) : (
            <span className="flex flex-col gap-2.5">{children}</span>
          );
        return (
          <li key={label} aria-current={i === shown ? "step" : undefined}>
            <Wrap>
            <span aria-hidden className={`h-[3px] rounded-full ${done ? "bg-success-solid" : active ? "bg-accent-bg" : "bg-strong"}`} />
            <span className="flex items-center gap-2">
              <span
                className={`flex size-5 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold ${
                  done ? "bg-success-bg text-success-fg" : active ? "bg-accent-bg text-fg-on-accent" : "border border-default text-fg-muted"
                }`}
              >
                {done ? <Check aria-hidden size={12} strokeWidth={3} /> : i + 1}
              </span>
              <span className="flex min-w-0 flex-col">
                <span className={`truncate type-body-sm ${active ? "font-semibold text-fg-primary" : done ? "text-fg-secondary" : "text-fg-muted"}`}>
                  {label}
                  {done && <span className="sr-only"> (done)</span>}
                </span>
                <span className="type-caption text-fg-muted">{done ? "Done" : active ? "Now" : "Later"}</span>
              </span>
            </span>
            </Wrap>
          </li>
        );
      })}
    </ol>
  );
}

function Draft({ ncr }: { ncr: NcrDetail }) {
  return (
    <section className="flex flex-col gap-2 app-card p-5">
      <h2 className="type-title-3 text-fg-primary">Draft</h2>
      <p className="type-body-sm text-fg-secondary">
        The investigation starts once every affected serial is found in the
        plant&apos;s data. Raise a new NCR with the serials from the complaint
        to investigate.
      </p>
      {ncr.serials.length > 0 && (
        <p className="font-mono type-caption text-fg-muted">
          {ncr.serials.join(", ")}
        </p>
      )}
    </section>
  );
}

/* ---- Step 1 · Contain (suggested range, adjust, confirm) ---------------------------------- */

function Kpi({
  value,
  label,
  tone,
}: {
  value: string;
  label: string;
  tone?: "danger";
}) {
  return (
    <div className="flex flex-col gap-0.5 bg-sunken px-4 py-3">
      <p
        className={`type-data-kpi tnum ${
          tone === "danger" ? "text-danger-fg" : "text-fg-primary"
        }`}
      >
        {value}
      </p>
      <p className="type-body-sm text-fg-secondary">{label}</p>
    </div>
  );
}

function limitLabel(r: SuspectRange): string {
  const top = r.limits[0];
  if (!top) return "outside a process limit";
  const what = top.parameter.replace(/_/g, " ");
  return `${top.side} ${num(top.lim)}${
    top.unit ? ` ${top.unit}` : ""
  } · ${what} at ${top.station}`;
}

const PLACE: Record<string, string> = {
  CUST: "at the customer",
  SCRAP: "already scrapped in-house",
  unknown: "with no recorded location",
};

function RangeFacts({ range }: { range: SuspectRange }) {
  const c = range.candidate;
  return (
    <>
      <div className="@container overflow-hidden rounded-card border border-subtle">
        <div className="grid grid-cols-2 gap-px bg-subtle @3xl:grid-cols-4">
          <Kpi value={num(range.parts)} label="suspect parts" />
          <Kpi
            value={num(range.out_of_limit)}
            label={limitLabel(range)}
            tone={range.out_of_limit ? "danger" : undefined}
          />
          <Kpi value={num(range.returned)} label="affected parts on this NCR" />
          <Kpi value={dayTime(c.from_ts)} label="range starts" />
        </div>
      </div>
      <p className="max-w-3xl type-body text-fg-primary">
        {c.reason} Everything outside it stays free to ship.
      </p>
      <p className="font-mono type-body-sm text-fg-secondary">
        {c.first_serial} → {c.last_serial}
      </p>
      <div className="flex flex-wrap gap-2">
        <Chip>trace · genealogy</Chip>
        {c.started_by && (
          <Chip>
            change · {c.started_by.tool_out} → {c.started_by.tool_in} at{" "}
            {c.started_by.station}, ToolChanges row {c.started_by.source_row}
          </Chip>
        )}
        {range.limits[0] && (
          <Chip>
            results · {range.limits[0].parameter.replace(/_/g, " ")} at{" "}
            {range.limits[0].station}
          </Chip>
        )}
        {range.caught_in_house > 0 && (
          <Chip>
            inspections · {num(range.caught_in_house)} caught in-house
          </Chip>
        )}
      </div>
    </>
  );
}

function Chip({ children }: { children: React.ReactNode }) {
  return (
    <span className="inline-flex h-6 items-center gap-1.5 rounded-input border border-default bg-surface px-2 type-caption text-fg-secondary">
      <span aria-hidden className="size-1.5 rounded-sm bg-accent-fg" />
      {children}
    </span>
  );
}

function Where({ range }: { range: SuspectRange }) {
  const rows = Object.entries(range.locations).sort((a, b) => b[1] - a[1]);
  return (
    <div className="flex flex-col gap-2">
      <h3 className="type-label text-fg-muted">Where they are now</h3>
      <ul className="grid gap-x-6 sm:grid-cols-2">
        {rows.map(([loc, n]) => (
          <li
            key={loc}
            className="flex items-baseline justify-between gap-3 border-b border-subtle py-2"
          >
            <span className="type-body-sm text-fg-primary">
              <span className="font-mono">{loc}</span>{" "}
              <span className="text-fg-secondary">
                {PLACE[loc] ?? "in stock: sort and hold"}
              </span>
            </span>
            <span className="type-body-sm font-medium text-fg-primary tnum">
              {num(n)}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function Contain({
  ncr,
  trace,
  canBlock,
}: {
  ncr: NcrDetail;
  trace: Trace | null;
  canBlock: boolean;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const [adjusting, setAdjusting] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const range = trace?.suggested ?? null;
  const tasks = range
    ? Object.entries(range.locations).filter(([loc]) => loc !== "SCRAP").length
    : 0;

  function pick(id: string) {
    setConfirming(false);
    router.replace(
      id === trace?.candidates[0]?.id
        ? pathname
        : `${pathname}?pick=${encodeURIComponent(id)}`,
      { scroll: false }
    );
  }

  async function confirm() {
    if (!range) return;
    setBusy(true);
    setProblem(null);
    try {
      await apiPost(`/ncrs/${ncr.id}/containment`, {
        pick: range.candidate.id,
      });
      router.replace(pathname, { scroll: false });
      router.refresh();
    } catch (err) {
      setBusy(false);
      setProblem(
        err instanceof ApiError
          ? err.message
          : "Something went wrong. Try again."
      );
    }
  }

  return (
    <section
      aria-labelledby="contain"
      className="flex flex-col gap-4 app-card p-5"
    >
      <div>
        <p className="type-label text-fg-muted">Step 1 · Containment</p>
        <h2 id="contain" className="type-title-2 text-fg-primary">
          Block only the parts that could be affected
        </h2>
      </div>
      {problem && (
        <p
          role="alert"
          className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg"
        >
          <OctagonX
            aria-hidden
            size={16}
            strokeWidth={1.5}
            className="mt-px shrink-0"
          />
          {problem}
        </p>
      )}
      {!range ? (
        <p className="type-body-sm text-fg-secondary">
          {trace && trace.check.unknown.length
            ? `${num(
                trace.check.unknown.length
              )} affected serials aren't in this plant's data, so there's nothing to trace yet. Import the period they were made in.`
            : "No run of one tool or one material lot holds every affected part, so there's no range to suggest. Check the serials, or import the missing period."}
        </p>
      ) : (
        <>
          <RangeFacts range={range} />
          <Where range={range} />
          {adjusting && trace && (
            <fieldset className="flex flex-col gap-1 rounded-card border border-subtle p-3">
              <legend className="px-1 type-label text-fg-muted">
                Runs that hold every affected part, shortest first
              </legend>
              {trace.candidates.map((c, i) => (
                <label
                  key={c.id}
                  className="flex cursor-pointer items-start gap-3 rounded-input px-2 py-2 hover:bg-sunken"
                >
                  <input
                    type="radio"
                    name="range"
                    checked={c.id === range.candidate.id}
                    onChange={() => pick(c.id)}
                    className="mt-1 accent-accent-fg"
                  />
                  <span className="flex min-w-0 flex-1 flex-col">
                    <span className="type-body-sm font-medium text-fg-primary">
                      {c.label} · {num(c.parts)} parts
                      {i === 0 ? " · suggested" : ""}
                    </span>
                    <span className="font-mono type-caption text-fg-muted">
                      {c.first_serial} → {c.last_serial} · {dayTime(c.from_ts)}{" "}
                      – {dayTime(c.to_ts)}
                    </span>
                  </span>
                </label>
              ))}
            </fieldset>
          )}
          {canBlock ? (
            confirming ? (
              <div
                role="group"
                aria-label="Confirm containment"
                className="flex flex-wrap items-center gap-3 rounded-card border border-warning-border bg-warning-bg p-3"
              >
                <p className="flex-1 type-body-sm text-warning-fg">
                  Block {num(range.parts)} parts ({range.candidate.label}) and
                  create {num(tasks)} containment task{tasks === 1 ? "" : "s"}?
                  The range is frozen on the NCR.
                </p>
                <button
                  type="button"
                  onClick={() => void confirm()}
                  disabled={busy}
                  className={primary}
                >
                  {busy && (
                    <LoaderCircle
                      aria-hidden
                      size={16}
                      className="animate-spin"
                    />
                  )}
                  Block {num(range.parts)} parts
                </button>
                <button
                  type="button"
                  onClick={() => setConfirming(false)}
                  disabled={busy}
                  className={ghost}
                >
                  Cancel
                </button>
              </div>
            ) : (
              <div className="flex flex-wrap items-center gap-3">
                <button
                  type="button"
                  onClick={() => setConfirming(true)}
                  className={primary}
                >
                  Confirm range and block {num(range.parts)} parts
                </button>
                <button
                  type="button"
                  onClick={() => setAdjusting((v) => !v)}
                  aria-expanded={adjusting}
                  className={secondary}
                >
                  {adjusting ? "Hide other ranges" : "Adjust range"}
                </button>
                <span className="type-caption text-fg-muted">
                  Creates sorting tasks for the floor tablet
                </span>
              </div>
            )
          ) : (
            <p className="type-body-sm text-fg-secondary">
              Only a quality engineer, quality head or plant head can confirm
              containment.
            </p>
          )}
        </>
      )}
    </section>
  );
}

/* ---- Contained: frozen range + live task progress ----------------------------------------- */

function Contained({
  ncr,
  range,
  canTick,
}: {
  ncr: NcrDetail;
  range: SuspectRange;
  canTick: boolean;
}) {
  const router = useRouter();
  const open = ncr.tasks.filter((t) => t.status === "open").length;

  // Floor ticks show here live: refresh from the server while any task is open.
  useEffect(() => {
    if (!open) return;
    const timer = setInterval(() => router.refresh(), POLL_MS);
    return () => clearInterval(timer);
  }, [open, router]);

  return (
    <div className="grid gap-5 xl:grid-cols-[1fr_380px]">
      <section
        aria-labelledby="blocked"
        className="flex flex-col gap-4 app-card p-5"
      >
        <div className="flex items-start gap-2">
          <ShieldCheck
            aria-hidden
            size={20}
            strokeWidth={1.5}
            className="mt-1 shrink-0 text-success-fg"
          />
          <div>
            <p className="type-label text-fg-muted">Step 1 · Containment</p>
            <h2 id="blocked" className="type-title-2 text-fg-primary">
              {num(range.parts)} parts blocked · {range.candidate.label}
            </h2>
            <p className="type-body-sm text-fg-secondary">
              Confirmed{ncr.contained_by ? ` by ${ncr.contained_by}` : ""}
              {ncr.contained_at ? ` · ${dayTime(ncr.contained_at)}` : ""}
            </p>
          </div>
        </div>
        <RangeFacts range={range} />
        <Where range={range} />
      </section>
      <div className="flex flex-col gap-3">
        <Tasks tasks={ncr.tasks} canTick={canTick} />
        <section className="flex flex-col gap-1 app-card p-4">
          <h2 className="type-label text-fg-muted">Next · Find cause</h2>
          <p className="type-body-sm text-fg-secondary">
            Rank the factors that differ between the good and the bad parts.
          </p>
          {ncr.status === "contained" && (
            <Link href={`/ncrs/${ncr.id}?step=1`} className="mt-1 self-start type-body-sm font-medium text-accent-fg hover:underline">
              Go to Find cause →
            </Link>
          )}
        </section>
      </div>
    </div>
  );
}

function Tasks({
  tasks,
  canTick,
}: {
  tasks: ContainmentTask[];
  canTick: boolean;
}) {
  const done = tasks.filter((t) => t.status === "done").length;
  return (
    <section
      aria-labelledby="tasks"
      className="flex flex-col gap-2 app-card p-4"
    >
      <div className="flex items-baseline justify-between gap-2">
        <h2 id="tasks" className="type-title-3 text-fg-primary">
          Containment tasks
        </h2>
        <span
          aria-live="polite"
          className="type-body-sm text-fg-secondary tnum"
        >
          {num(done)} of {num(tasks.length)} done
        </span>
      </div>
      {tasks.length === 0 ? (
        <p className="type-body-sm text-fg-secondary">
          Nothing to sort: every suspect part is already scrapped.
        </p>
      ) : (
        <ul className="flex flex-col">
          {tasks.map((t) => (
            <TaskRow
              key={t.id}
              task={t}
              canTick={canTick && t.kind === "customer"}
            />
          ))}
        </ul>
      )}
      <p className="type-caption text-fg-muted">
        Sorting tasks are ticked on the{" "}
        <a
          href="/floor/containment"
          target="_blank"
          rel="noopener"
          className="text-accent-fg hover:underline"
        >
          floor tablet
        </a>
        ; this list updates every few seconds.
      </p>
    </section>
  );
}

function TaskRow({
  task,
  canTick,
}: {
  task: ContainmentTask;
  canTick: boolean;
}) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  async function tick() {
    setBusy(true);
    setProblem(null);
    try {
      await apiPost(`/containment-tasks/${task.id}/done`, {});
      router.refresh();
    } catch (err) {
      setProblem(
        err instanceof ApiError
          ? err.message
          : "Something went wrong. Try again."
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <li className="flex items-start justify-between gap-3 border-b border-subtle py-2.5 last:border-b-0">
      <div className="flex min-w-0 flex-col gap-0.5">
        <span className="type-body-sm font-medium text-fg-primary">
          {task.title}
        </span>
        <span className="type-caption text-fg-secondary tnum">
          {num(task.parts)} parts
          {task.status === "done"
            ? ` · done by ${task.done_by ?? "—"}${
                task.done_at ? ` at ${time(task.done_at)}` : ""
              }`
            : task.kind === "sort"
            ? " · on the floor tablet"
            : ""}
          {task.note ? ` · “${task.note}”` : ""}
        </span>
        {problem && (
          <span className="type-caption text-danger-fg">{problem}</span>
        )}
      </div>
      {task.status === "done" ? (
        <span className="inline-flex h-6 shrink-0 items-center gap-1 rounded-full border border-success-border bg-success-bg px-2 type-caption font-medium text-success-fg">
          <CircleCheck aria-hidden size={12} />
          Done
        </span>
      ) : canTick ? (
        <button
          type="button"
          onClick={() => void tick()}
          disabled={busy}
          className={`${secondary} h-control-sm shrink-0 px-2.5 type-body-sm`}
        >
          {busy ? "Saving…" : "Mark done"}
        </button>
      ) : (
        <span className="inline-flex h-6 shrink-0 items-center rounded-full border border-warning-border bg-warning-bg px-2 type-caption font-medium text-warning-fg">
          Open
        </span>
      )}
    </li>
  );
}
