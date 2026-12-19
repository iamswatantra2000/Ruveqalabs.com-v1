"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";

import { pieceWord, unitWord } from "./by-hand";
import { btn, Card, Cols, Group, Spin } from "./flow-ui";
import { Numbers, Where } from "./range-parts";
import { StepPage } from "./step-page";
import { dayTime, num } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type NcrDetail, type Trace } from "@/lib/api/types";

/** Contain, when no run holds every affected part but one holds most: show what they share and the
 *  ones that don't, and let the engineer decide. Nothing is chosen for them, and a choice needs a
 *  reason, which goes into D3. */
export function MostShare({ ncr, trace, canRaise, canBlock, onByHand }: { ncr: NcrDetail; trace: Trace; canRaise: boolean; canBlock: boolean; onByHand: () => void }) {
  const router = useRouter();
  const pathname = usePathname();
  const [why, setWhy] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const kind = trace.check.unit_kind ?? "serial";
  const range = trace.suggested;
  const total = trace.check.found.length;
  const best = range?.candidate ?? trace.candidates[0]!;
  const out = best.missing ?? [];

  async function block() {
    if (!range) return;
    setBusy(true);
    setProblem(null);
    try {
      await apiPost(`/ncrs/${ncr.id}/containment`, { pick: range.candidate.id, reason: why.trim() });
      router.replace(`${pathname}?step=0`);
      router.refresh();
    } catch (err) {
      setBusy(false);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }

  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={`${num(total - out.length)} of ${num(total)} ${unitWord(kind, total)} share this.`}
      rest={range ? (why.trim().length < 5 ? "Say why the rest differ." : "The range is then fixed on this NCR.") : out.length === 1 ? "One doesn't." : `${num(out.length)} don't.`}
      problem={problem}
      actions={
        canBlock && (
          <>
            <button type="button" className={btn.ghost} onClick={onByHand} disabled={busy}>
              Set the range yourself
            </button>
            {range && (
              <button type="button" className={btn.primary} onClick={() => void block()} disabled={busy || why.trim().length < 5}>
                <Spin on={busy} /> Block {num(range.parts)} {pieceWord(kind, range.parts)}
              </button>
            )}
          </>
        )
      }
    >
      <Cols
        side={
          <Card title="The ones that don't fit">
            <p className="font-mono type-body-sm break-words text-fg-primary">
              {out.slice(0, 12).join(", ")}
              {out.length > 12 ? ` and ${num(out.length - 12)} more` : ""}
            </p>
            <p className="type-body-sm text-fg-secondary">Look at them first. They may have a different problem, or the cause may be something else.</p>
            {canRaise && (
              <Link href={`/ncrs/${ncr.id}/edit`} transitionTypes={["nav-forward"]} className={`${btn.ghostSm} self-start`}>
                Take them off this NCR
              </Link>
            )}
          </Card>
        }
      >
        <Group title="What most of them share">
          <fieldset className="qi-card fl-list" disabled={busy || !canBlock}>
            <legend className="sr-only">Pick the range to block</legend>
            {trace.candidates.map((c) => {
              const on = c.id === range?.candidate.id;
              const gone = c.missing?.length ?? 0;
              return (
                <label key={c.id} className={`flex cursor-pointer items-center gap-4 px-7 py-5 duration-fast ${on ? "bg-accent-subtle" : "hover:bg-sunken"}`}>
                  <input
                    type="radio"
                    name="range"
                    checked={on}
                    onChange={() => router.replace(`${pathname}?pick=${encodeURIComponent(c.id)}`, { scroll: false })}
                    className="size-5 shrink-0 accent-accent-bg"
                  />
                  <span className="flex min-w-0 flex-col gap-1">
                    <span className="type-body font-semibold text-fg-primary">
                      {c.label} · {num(c.parts)} {pieceWord(kind, c.parts)}
                    </span>
                    <span className="type-body-sm text-fg-muted tnum">
                      {num(total - gone)} of {num(total)} · {dayTime(c.made_from ?? c.from_ts, ncr.time_zone)} to {dayTime(c.to_ts, ncr.time_zone)}
                    </span>
                  </span>
                </label>
              );
            })}
          </fieldset>
        </Group>
        {range && canBlock && (
          <label className="flex flex-col gap-2 type-caption text-fg-secondary">
            Why {out.length === 1 ? "does the other one" : "do the others"} differ? It goes into D3.
            <textarea value={why} onChange={(e) => setWhy(e.target.value)} rows={3} maxLength={500} disabled={busy} placeholder="e.g. That part has a handling scratch, not this defect" className="pt-field type-body" />
          </label>
        )}
        {!canBlock && <p className="type-body-sm text-fg-muted">A quality engineer, quality head or plant head confirms containment.</p>}
      </Cols>
      {range && (
        <>
          <Numbers range={range} tz={ncr.time_zone} />
          <Where range={range} />
        </>
      )}
    </StepPage>
  );
}
