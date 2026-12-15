"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { btn, Calm, Card, Cols, Group, Source, Spin, Tag } from "./flow-ui";
import { currentStep, StepPage } from "./step-page";
import { ActClose, Approve, FindCause, Write8D } from "@/features/eightd/stages";
import { dayTime, num, time } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ContainmentTask, type NcrDetail, type SuspectRange, type Trace } from "@/lib/api/types";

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

/** NCR workspace (Figma 07–11): one step on screen at a time. `?step=` looks back at a
 *  finished step. */
export function Workspace({ ncr, trace, canBlock, canTick, canInvestigate, canApprove, meId, view }: Props) {
  const current = Math.min(currentStep(ncr), 4);
  const shown = view !== null && view <= current ? view : current;
  if (shown === 1) return <FindCause ncr={ncr} canAct={canInvestigate} />;
  if (shown === 2) return <Write8D ncr={ncr} canAct={canInvestigate} />;
  if (shown === 3) return <Approve ncr={ncr} canApprove={canApprove} meId={meId} />;
  if (shown === 4) return <ActClose ncr={ncr} canAct={canInvestigate || canApprove} canApprove={canApprove} />;
  if (ncr.status === "draft") return <Draft ncr={ncr} />;
  if (ncr.containment) return <Contained ncr={ncr} range={ncr.containment} canTick={canTick} canInvestigate={canInvestigate} />;
  return <Contain ncr={ncr} trace={trace} canBlock={canBlock} />;
}

/** The first serials, enough to recognise the batch; a full list of hundreds is a wall. */
function SerialList({ serials }: { serials: string[] }) {
  const more = serials.length - 8;
  return (
    <span className="mt-4 flex flex-wrap gap-x-5 gap-y-1.5 font-mono text-[12.5px] text-fg-muted">
      {serials.slice(0, 8).map((s) => (
        <span key={s} className="whitespace-nowrap">
          {s}
        </span>
      ))}
      {more > 0 && <span>and {num(more)} more</span>}
    </span>
  );
}

function Draft({ ncr }: { ncr: NcrDetail }) {
  return (
    <StepPage ncr={ncr} shown={0} lead="This NCR is a draft." rest="It needs its serials.">
      <Calm title="The investigation hasn't started">
        It starts once every affected serial is found in the plant&apos;s data. Raise a new NCR with the serials from the complaint to investigate.
        {ncr.serials.length > 0 && <SerialList serials={ncr.serials} />}
      </Calm>
    </StepPage>
  );
}

/* ---- Step 1 · Contain (suggested range, adjust, confirm) ---------------------------------- */

function Numbers({ range }: { range: SuspectRange }) {
  const top = range.limits[0];
  const cells: { label: string; value: string; note: string; danger?: boolean }[] = [
    { label: "Suspect parts", value: num(range.parts), note: range.candidate.label },
    {
      label: top ? `${top.side === "above" ? "Above" : "Below"} ${num(top.lim)}${top.unit ? ` ${top.unit}` : ""}` : "Outside a limit",
      value: num(range.out_of_limit),
      note: top ? `${top.parameter.replace(/_/g, " ")} at ${top.station}` : "no process limit broken",
      danger: range.out_of_limit > 0,
    },
    { label: "Affected on this NCR", value: num(range.returned), note: "all inside the range" },
    { label: "Range starts", value: dayTime(range.candidate.from_ts), note: `to ${dayTime(range.candidate.to_ts)}` },
  ];
  return (
    <section aria-label="The suspect range" className="qi-card qi-kpis pt-rise pt-rise-3">
      {cells.map((c) => (
        <div key={c.label} className="qi-kpi">
          <span className="type-caption text-fg-muted">{c.label}</span>
          <span className={`qi-value tnum ${c.value.length > 9 ? "text-[21px]!" : ""} ${c.danger ? "text-danger-fg" : "text-fg-primary"}`}>{c.value}</span>
          <span className={`type-caption ${c.danger ? "text-danger-fg" : "text-fg-muted"}`}>{c.note}</span>
        </div>
      ))}
    </section>
  );
}

const PLACE: Record<string, string> = {
  CUST: "At the customer",
  SCRAP: "Already scrapped in-house",
  unknown: "No recorded location",
};

function Where({ range }: { range: SuspectRange }) {
  const rows = Object.entries(range.locations).sort((a, b) => b[1] - a[1]);
  return (
    <Group title="Where they are now">
      <ul className="qi-card fl-list">
        {rows.map(([loc, n]) => (
          <li key={loc} className="flex items-center gap-5 px-7 py-4">
            <span className="w-20 shrink-0 truncate font-mono text-[12.5px] text-fg-muted">{loc}</span>
            <span className="min-w-0 flex-1 type-body text-fg-primary">{PLACE[loc] ?? "In stock, sort and hold"}</span>
            <span className="type-body font-semibold text-fg-primary tnum">{num(n)}</span>
          </li>
        ))}
      </ul>
    </Group>
  );
}

function Why({ range }: { range: SuspectRange }) {
  const c = range.candidate;
  return (
    <Card title="Why this range">
      <p className="type-body text-fg-secondary">{c.reason} Everything outside it stays free to ship.</p>
      <p className="font-mono type-caption break-words text-fg-muted">
        {c.first_serial} → {c.last_serial}
      </p>
      <div className="flex flex-col items-start gap-2">
        <Source>trace · genealogy</Source>
        {c.started_by && (
          <Source>
            ToolChanges · row {c.started_by.source_row} · {c.started_by.tool_out} → {c.started_by.tool_in}
          </Source>
        )}
        {range.limits[0] && (
          <Source>
            results · {range.limits[0].parameter.replace(/_/g, " ")} at {range.limits[0].station}
          </Source>
        )}
        {range.caught_in_house > 0 && <Source>inspections · {num(range.caught_in_house)} caught in-house</Source>}
      </div>
    </Card>
  );
}

function Contain({ ncr, trace, canBlock }: { ncr: NcrDetail; trace: Trace | null; canBlock: boolean }) {
  const router = useRouter();
  const pathname = usePathname();
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const range = trace?.suggested ?? null;

  function pick(id: string) {
    router.replace(id === trace?.candidates[0]?.id ? pathname : `${pathname}?pick=${encodeURIComponent(id)}`, { scroll: false });
  }

  async function confirm() {
    if (!range) return;
    setBusy(true);
    setProblem(null);
    try {
      await apiPost(`/ncrs/${ncr.id}/containment`, { pick: range.candidate.id });
      // Stay on step 1: the new sorting tasks are what the person needs to see next.
      router.replace(`${pathname}?step=0`);
      router.refresh();
    } catch (err) {
      setBusy(false);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }

  if (!trace || !range) {
    const missing = trace?.check.unknown.length ?? 0;
    return (
      <StepPage
        ncr={ncr}
        shown={0}
        lead={missing ? `${num(missing)} serial${missing === 1 ? " isn't" : "s aren't"} in the plant data.` : "No single range holds every part."}
        rest={missing ? "Add the missing days." : "Check the serials."}
        actions={
          <Link href="/imports" transitionTypes={["nav-forward"]} className={btn.primary}>
            Add plant data
          </Link>
        }
      >
        <Calm title={missing ? "There's nothing to trace yet" : "These parts don't share a tool or a lot"}>
          {missing
            ? "Import the period these parts were made in, then come back to this NCR."
            : "No run of one tool or one material lot holds every affected part, so there's no safe range to suggest. A serial may be wrong, or some production data may be missing."}
          <SerialList serials={missing ? trace!.check.unknown : ncr.serials} />
        </Calm>
      </StepPage>
    );
  }

  if (confirming) {
    const places = Object.keys(range.locations).filter((loc) => loc !== "SCRAP");
    return (
      <StepPage
        ncr={ncr}
        shown={0}
        lead={`Block ${num(range.parts)} parts?`}
        rest="The range is then fixed on this NCR."
        problem={problem}
        actions={
          <>
            <button type="button" className={btn.ghost} onClick={() => setConfirming(false)} disabled={busy}>
              Cancel
            </button>
            <button type="button" className={btn.primary} onClick={() => void confirm()} disabled={busy}>
              <Spin on={busy} /> Yes, block them
            </button>
          </>
        }
      >
        <Cols
          side={
            <Card title="What happens next">
              <p className="type-body text-fg-secondary">
                {places.length === 0
                  ? "Every suspect part is already scrapped, so there is nothing to sort."
                  : `${places.length} task${places.length === 1 ? " is" : "s are"} created, one per place the parts are: ${places.join(", ")}. The floor team sees the sorting tasks on the tablet.`}
              </p>
            </Card>
          }
        >
          <Group title="Ranges that hold every affected part">
            <fieldset className="qi-card fl-list" disabled={busy}>
              <legend className="sr-only">Pick the range to block</legend>
              {trace.candidates.map((c, i) => {
                const on = c.id === range.candidate.id;
                return (
                  <label key={c.id} className={`flex cursor-pointer items-center gap-4 px-7 py-5 duration-fast ${on ? "bg-accent-subtle" : "hover:bg-sunken"}`}>
                    <input type="radio" name="range" checked={on} onChange={() => pick(c.id)} className="size-5 shrink-0 accent-accent-bg" />
                    <span className="flex min-w-0 flex-col gap-1">
                      <span className="type-body font-semibold text-fg-primary">
                        {c.label} · {num(c.parts)} parts{i === 0 ? " · suggested" : ""}
                      </span>
                      <span className="type-body-sm text-fg-muted tnum">
                        {dayTime(c.from_ts)} to {dayTime(c.to_ts)}
                      </span>
                    </span>
                  </label>
                );
              })}
            </fieldset>
          </Group>
        </Cols>
      </StepPage>
    );
  }

  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={`${num(range.parts)} parts could be affected.`}
      rest="Contain them first."
      actions={
        canBlock && (
          <>
            {trace.candidates.length > 1 && (
              <button type="button" className={btn.ghost} onClick={() => setConfirming(true)}>
                Adjust range
              </button>
            )}
            <button type="button" className={btn.primary} onClick={() => setConfirming(true)}>
              Block {num(range.parts)} parts
            </button>
          </>
        )
      }
    >
      <Numbers range={range} />
      <Cols side={<Why range={range} />}>
        <Where range={range} />
        {!canBlock && <p className="type-body-sm text-fg-muted">A quality engineer, quality head or plant head confirms containment.</p>}
      </Cols>
    </StepPage>
  );
}

/* ---- Contained: frozen range + live task progress ----------------------------------------- */

function Contained({ ncr, range, canTick, canInvestigate }: { ncr: NcrDetail; range: SuspectRange; canTick: boolean; canInvestigate: boolean }) {
  const router = useRouter();
  const pathname = usePathname();
  const total = ncr.tasks.length;
  const done = ncr.tasks.filter((t) => t.status === "done").length;

  // Floor ticks show here live: refresh from the server while any task is open.
  useEffect(() => {
    if (done === total) return;
    const timer = setInterval(() => router.refresh(), POLL_MS);
    return () => clearInterval(timer);
  }, [done, total, router]);

  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={`${num(range.parts)} parts are blocked.`}
      rest={total ? `${num(done)} of ${num(total)} task${total === 1 ? " is" : "s are"} done.` : "There is nothing to sort."}
      actions={
        ncr.status === "contained" &&
        canInvestigate && (
          <Link href={pathname} className={btn.primary}>
            Find the cause <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </Link>
        )
      }
    >
      <Cols
        side={
          <>
            <Why range={range} />
            <p className="px-1 type-body-sm text-fg-muted">
              Confirmed{ncr.contained_by ? ` by ${ncr.contained_by}` : ""}
              {ncr.contained_at ? `, ${dayTime(ncr.contained_at)}` : ""}.
            </p>
          </>
        }
      >
        {total > 0 && (
          <Group title="Containment tasks">
            <ul className="qi-card fl-list" aria-live="polite">
              {ncr.tasks.map((t) => (
                <TaskRow key={t.id} task={t} canTick={canTick && t.kind === "customer"} />
              ))}
            </ul>
            <p className="type-body-sm text-fg-muted">
              Sorting tasks are ticked on the{" "}
              <a href="/floor/containment" target="_blank" rel="noopener" className="text-accent-fg hover:underline">
                floor tablet
              </a>
              . This list updates by itself.
            </p>
          </Group>
        )}
        <Where range={range} />
      </Cols>
    </StepPage>
  );
}

function TaskRow({ task, canTick }: { task: ContainmentTask; canTick: boolean }) {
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
    <li className="flex items-center justify-between gap-5 px-7 py-5">
      <div className="flex min-w-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{task.title}</span>
        <span className="type-body-sm text-fg-muted tnum">
          {num(task.parts)} parts
          {task.status === "done"
            ? ` · done by ${task.done_by ?? "—"}${task.done_at ? ` at ${time(task.done_at)}` : ""}`
            : task.kind === "sort"
              ? " · on the floor tablet"
              : ""}
          {task.note ? ` · “${task.note}”` : ""}
        </span>
        {problem && (
          <span role="alert" className="type-body-sm text-danger-fg">
            {problem}
          </span>
        )}
      </div>
      {task.status === "done" ? (
        <Tag tone="success" dot>
          Done
        </Tag>
      ) : canTick ? (
        <button type="button" onClick={() => void tick()} disabled={busy} className={btn.ghostSm}>
          {busy ? "Saving…" : "Mark done"}
        </button>
      ) : (
        <Tag tone="warning">Open</Tag>
      )}
    </li>
  );
}
