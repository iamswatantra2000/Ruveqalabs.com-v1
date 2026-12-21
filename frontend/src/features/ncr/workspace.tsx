"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ListedTasks, ListParts, pieceWord, unitWord } from "./by-hand";
import { btn, Calm, Card, Cols, Group, Source, Spin, Tag } from "./flow-ui";
import { ManualRange } from "./manual-range";
import { MostShare } from "./most-share";
import { Numbers, Where, placeOf } from "./range-parts";
import { currentStep, StepPage } from "./step-page";
import { FindCauseByHand } from "@/features/eightd/find-cause-by-hand";
import { ActClose, Approve, FindCause, Write8D } from "@/features/eightd/stages";
import { dayTime, num, time } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ContainmentTask, type NcrDetail, type ListedParts, type SuspectRange, type Trace } from "@/lib/api/types";

const POLL_MS = 5000;

type Props = {
  ncr: NcrDetail;
  trace: Trace | null;
  canRaise: boolean;
  canBlock: boolean;
  canTick: boolean;
  canInvestigate: boolean;
  canApprove: boolean;
  /** 8D investigators and supplier quality engineers may mark the supplier that caused it. */
  canMarkSupplier?: boolean;
  meId: string;
  view: number | null;
};

/** NCR workspace (Figma 07–11): one step on screen at a time. `?step=` looks back at a
 *  finished step. */
export function Workspace({ ncr, trace, canRaise, canBlock, canTick, canInvestigate, canApprove, canMarkSupplier = false, meId, view }: Props) {
  const current = Math.min(currentStep(ncr), 4);
  const shown = view !== null && view <= current ? view : current;
  if (shown === 1 && ncr.containment?.by_hand) return <FindCauseByHand ncr={ncr} canAct={canInvestigate} />;
  if (shown === 1) return <FindCause ncr={ncr} canAct={canInvestigate} canMarkSupplier={canMarkSupplier} />;
  if (shown === 2) return <Write8D ncr={ncr} canAct={canInvestigate} />;
  if (shown === 3) return <Approve ncr={ncr} canApprove={canApprove} meId={meId} />;
  if (shown === 4) return <ActClose ncr={ncr} canAct={canInvestigate || canApprove} canApprove={canApprove} />;
  if (ncr.status === "draft") return <Draft ncr={ncr} canRaise={canRaise} />;
  if (ncr.containment) return <Contained ncr={ncr} range={ncr.containment} canTick={canTick} canInvestigate={canInvestigate} />;
  // Typed numbers turn into plant data once an export holds them all; then they are traced.
  const inData = trace !== null && trace.check.found.length > 0 && trace.check.unknown.length === 0;
  if (ncr.by_hand && !inData) return <ListParts ncr={ncr} canRaise={canRaise} canBlock={canBlock} />;
  return <Contain ncr={ncr} trace={trace} canRaise={canRaise} canBlock={canBlock} />;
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

function Draft({ ncr, canRaise }: { ncr: NcrDetail; canRaise: boolean }) {
  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead="This NCR is a draft."
      rest={ncr.by_hand ? "Finish it to start." : ncr.serials.length ? `Check its ${ncr.unit_kind}s.` : "It needs its serials or lots."}
      actions={
        canRaise && (
          <Link href={`/ncrs/${ncr.id}/edit`} transitionTypes={["nav-forward"]} className={btn.primary}>
            Finish the draft <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </Link>
        )
      }
    >
      <Calm title="The investigation hasn't started">
        {ncr.by_hand ? "It starts once the affected parts are filled in." : `It starts once every affected ${ncr.unit_kind} is found in the plant's data.`}
        {ncr.serials.length > 0 && <SerialList serials={ncr.serials} />}
      </Calm>
    </StepPage>
  );
}

/* ---- Step 1 · Contain (suggested range, adjust, confirm) ---------------------------------- */

function Why({ range }: { range: SuspectRange }) {
  const c = range.candidate;
  return (
    <Card title="Why this range">
      <p className="type-body text-fg-secondary">{c.reason} Everything outside it stays free to ship.</p>
      <p className="font-mono type-caption break-words text-fg-muted">
        {c.first_serial} → {c.last_serial}
      </p>
      <div className="flex flex-col items-start gap-2">
        <Source>{c.kind === "manual" ? `production · finished ${unitWord(range.unit_kind ?? "serial", 2)}` : "trace · genealogy"}</Source>
        {c.started_by && (
          <Source>
            ToolChanges · row {c.started_by.source_row} · {c.started_by.tool_out} → {c.started_by.tool_in}
          </Source>
        )}
        {range.why_not_all && (
          <p className="type-body-sm text-fg-secondary">
            Not in it: <span className="font-mono">{c.missing?.join(", ")}</span>. {range.why_not_all}
          </p>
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

function Contain({ ncr, trace, canRaise, canBlock }: { ncr: NcrDetail; trace: Trace | null; canRaise: boolean; canBlock: boolean }) {
  const router = useRouter();
  const pathname = usePathname();
  const [confirming, setConfirming] = useState(false);
  const [byHand, setByHand] = useState(false);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const range = trace?.suggested ?? null;
  const kind = trace?.check.unit_kind ?? ncr.unit_kind;
  const pieces = range ? `${num(range.parts)} ${pieceWord(kind, range.parts)}` : "";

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

  if (byHand && trace) return <ManualRange ncr={ncr} check={trace.check} onCancel={() => setByHand(false)} />;

  // No run holds them all, but some hold most (runs that miss a part are only listed then).
  if (trace && trace.candidates.some((c) => c.missing?.length)) return <MostShare ncr={ncr} trace={trace} canRaise={canRaise} canBlock={canBlock} onByHand={() => setByHand(true)} />;

  if (!trace || !range) {
    const missing = trace?.check.unknown.length ?? 0;
    const canSet = canBlock && trace !== null && missing === 0 && trace.line !== null;
    return (
      <StepPage
        ncr={ncr}
        shown={0}
        lead={missing ? `${num(missing)} ${kind}${missing === 1 ? " isn't" : "s aren't"} in the plant data.` : `No single range holds every ${unitWord(kind, 1)}.`}
        rest={missing ? "Add the missing days." : canSet ? "Set it yourself." : `Check the ${kind}s.`}
        actions={
          <>
            {canRaise && (
              <Link href={`/ncrs/${ncr.id}/edit`} transitionTypes={["nav-forward"]} className={btn.ghost}>
                Change the {kind}s
              </Link>
            )}
            {canSet ? (
              <button type="button" className={btn.primary} onClick={() => setByHand(true)}>
                Set the range
              </button>
            ) : (
              <Link href="/imports" transitionTypes={["nav-forward"]} className={btn.primary}>
                Add plant data
              </Link>
            )}
          </>
        }
      >
        <Calm title={missing ? "There's nothing to trace yet" : `These ${unitWord(kind, 2)} don't share a tool or a material`}>
          {missing
            ? "Import the period these parts were made in, then come back to this NCR."
            : "No run of one tool or one material lot holds most of them, so there's no range to suggest. If the numbers are right, choose where the suspect parts start and end."}
          <SerialList serials={missing ? trace!.check.unknown : ncr.serials} />
        </Calm>
      </StepPage>
    );
  }

  if (confirming) {
    const places = Object.keys(range.locations).filter((loc) => placeOf(range, loc) !== "scrapped");
    return (
      <StepPage
        ncr={ncr}
        shown={0}
        lead={`Block ${pieces}?`}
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
          <Group title={`Ranges that hold every affected ${unitWord(kind, 1)}`}>
            <fieldset className="qi-card fl-list" disabled={busy}>
              <legend className="sr-only">Pick the range to block</legend>
              {trace.candidates.map((c, i) => {
                const on = c.id === range.candidate.id;
                return (
                  <label key={c.id} className={`flex cursor-pointer items-center gap-4 px-7 py-5 duration-fast ${on ? "bg-accent-subtle" : "hover:bg-sunken"}`}>
                    <input type="radio" name="range" checked={on} onChange={() => pick(c.id)} className="size-5 shrink-0 accent-accent-bg" />
                    <span className="flex min-w-0 flex-col gap-1">
                      <span className="type-body font-semibold text-fg-primary">
                        {c.label} · {num(c.parts)} {pieceWord(kind, c.parts)}{i === 0 ? " · suggested" : ""}
                      </span>
                      <span className="type-body-sm text-fg-muted tnum">
                        {dayTime(c.made_from ?? c.from_ts, ncr.time_zone)} to {dayTime(c.to_ts, ncr.time_zone)}
                      </span>
                    </span>
                  </label>
                );
              })}
            </fieldset>
          </Group>
          <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setByHand(true)} disabled={busy}>
            None of these? Set the range yourself
          </button>
        </Cols>
      </StepPage>
    );
  }

  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={`${pieces} could be affected.`}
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
              Block {pieces}
            </button>
          </>
        )
      }
    >
      <Numbers range={range} tz={ncr.time_zone} />
      <Cols
        side={
          <>
            <Why range={range} />
            {canRaise && (
              <Link href={`/ncrs/${ncr.id}/edit`} transitionTypes={["nav-forward"]} className={`${btn.ghostSm} self-start`}>
                Change the complaint or {kind}s
              </Link>
            )}
          </>
        }
      >
        <Where range={range} />
        {!canBlock && <p className="type-body-sm text-fg-muted">A quality engineer, quality head or plant head confirms containment.</p>}
      </Cols>
    </StepPage>
  );
}

/* ---- Contained: frozen range + live task progress ----------------------------------------- */

function Contained({ ncr, range, canTick, canInvestigate }: { ncr: NcrDetail; range: SuspectRange | ListedParts; canTick: boolean; canInvestigate: boolean }) {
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

  const tasks = (
    <ul className="qi-card fl-list" aria-live="polite">
      {ncr.tasks.map((t) => (
        <TaskRow tz={ncr.time_zone} key={t.id} task={t} unit={pieceWord(range.unit_kind ?? "serial", t.parts)} canTick={canTick && t.kind === "customer"} />
      ))}
    </ul>
  );
  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={`${num(range.parts)} ${pieceWord(range.unit_kind ?? "serial", range.parts)} ${range.parts === 1 ? "is" : "are"} blocked.`}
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
      {range.by_hand ? (
        <ListedTasks who={ncr.contained_by ?? undefined}>{total > 0 && tasks}</ListedTasks>
      ) : (
      <Cols
        side={
          <>
            <Why range={range} />
            <p className="px-1 type-body-sm text-fg-muted">
              Confirmed{ncr.contained_by ? ` by ${ncr.contained_by}` : ""}
              {ncr.contained_at ? `, ${dayTime(ncr.contained_at, ncr.time_zone)}` : ""}.
            </p>
          </>
        }
      >
        {total > 0 && (
          <Group title="Containment tasks">
            {tasks}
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
      )}
    </StepPage>
  );
}

function TaskRow({ task, tz, unit, canTick }: { task: ContainmentTask; tz: string; unit: string; canTick: boolean }) {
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
          {num(task.parts)} {unit}
          {task.status === "done"
            ? ` · done by ${task.done_by ?? "—"}${task.done_at ? ` at ${time(task.done_at, tz)}` : ""}`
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
          <Spin on={busy} /> {busy ? "Saving…" : "Mark done"}
        </button>
      ) : (
        <Tag tone="warning">Open</Tag>
      )}
    </li>
  );
}
