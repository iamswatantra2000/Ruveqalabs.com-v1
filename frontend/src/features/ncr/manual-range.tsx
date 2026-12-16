"use client";

import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";

import { btn, Card, Cols, Spin } from "./flow-ui";
import { Numbers, Where } from "./range-parts";
import { StepPage } from "./step-page";
import { dayTime, num, TZ } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type NcrDetail, type SerialCheck, type SuspectRange } from "@/lib/api/types";

const PARTS = new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });

/** An ISO time as a datetime-local value in plant time. */
function toLocal(iso: string | null): string {
  if (!iso) return "";
  const p = Object.fromEntries(PARTS.formatToParts(new Date(iso)).map((x) => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`;
}
/** Back to an exact time. The end covers its whole minute, so a part made in it is inside. */
const fromLocal = (v: string, end: boolean) => `${v}:${end ? "59.999" : "00"}+05:30`;

/** Contain, when no tool run or lot fits: the person says where the suspect parts start and end
 *  and why. They see what it would block before they can block it. */
export function ManualRange({ ncr, check, onCancel }: { ncr: NcrDetail; check: SerialCheck; onCancel: () => void }) {
  const router = useRouter();
  const pathname = usePathname();
  const [by, setBy] = useState<"time" | "serial">("time");
  const [times, setTimes] = useState({ from: toLocal(check.first_at), to: toLocal(check.last_at) });
  const [serials, setSerials] = useState({ from: "", to: "" });
  const [reason, setReason] = useState("");
  const [range, setRange] = useState<SuspectRange | null>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  const value = by === "time" ? times : serials;
  const ends =
    by === "time"
      ? { from_ts: fromLocal(times.from, false), to_ts: fromLocal(times.to, true) }
      : { from_serial: serials.from.trim(), to_serial: serials.to.trim() };

  /** Any change to the ends makes the numbers on screen wrong, so they go. */
  function change(k: "from" | "to", v: string) {
    (by === "time" ? setTimes : setSerials)((old) => ({ ...old, [k]: v }));
    setRange(null);
    setProblem(null);
  }

  async function act(call: () => Promise<void>) {
    setBusy(true);
    setProblem(null);
    try {
      await call();
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }
  const look = () => act(async () => setRange(await apiPost<SuspectRange>(`/ncrs/${ncr.id}/range-check`, ends)));
  const block = () =>
    act(async () => {
      await apiPost(`/ncrs/${ncr.id}/containment`, { manual: { ...ends, reason } });
      router.replace(`${pathname}?step=0`);
      router.refresh();
    });

  const label = "flex min-w-0 flex-col gap-2 type-caption text-fg-secondary";
  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={range ? `Block ${num(range.parts)} parts?` : "Which parts are suspect?"}
      rest={range ? (reason.trim().length < 5 ? "Say why first." : "The range is then fixed on this NCR.") : "Say where they start and end."}
      problem={problem}
      actions={
        <>
          <button type="button" className={btn.ghost} onClick={onCancel} disabled={busy}>
            Cancel
          </button>
          {range ? (
            <button type="button" className={btn.primary} onClick={() => void block()} disabled={busy || reason.trim().length < 5}>
              <Spin on={busy} /> Block {num(range.parts)} parts
            </button>
          ) : (
            <button type="button" className={btn.primary} onClick={() => void look()} disabled={busy || !value.from.trim() || !value.to.trim()}>
              <Spin on={busy} /> Check the range
            </button>
          )}
        </>
      }
    >
      <Cols
        side={
          <Card title="Choosing the range">
            <p className="type-body-sm text-fg-secondary">
              Every part finished between the two ends is blocked, so it has to hold every affected part.
              {check.first_at && check.last_at ? ` Those were finished from ${dayTime(check.first_at)} to ${dayTime(check.last_at)}.` : ""}
            </p>
            <p className="type-body-sm text-fg-secondary">If you aren&apos;t sure when the problem began, start earlier.</p>
          </Card>
        }
      >
        <fieldset disabled={busy} className="qi-card grid gap-7 p-8 sm:grid-cols-2">
          <legend className="sr-only">The suspect range</legend>
          <div role="radiogroup" aria-label="Set the range by" className="flex gap-7 sm:col-span-2">
            {(["time", "serial"] as const).map((k) => (
              <label key={k} className="flex min-h-11 cursor-pointer items-center gap-3 type-body text-fg-primary">
                <input
                  type="radio"
                  name="by"
                  checked={by === k}
                  onChange={() => {
                    setBy(k);
                    setRange(null);
                    setProblem(null);
                  }}
                  className="size-5 accent-accent-bg"
                />
                {k === "time" ? "By time" : "By serial"}
              </label>
            ))}
          </div>
          {(["from", "to"] as const).map((k) => (
            <label key={`${by}-${k}`} className={label}>
              {k === "from" ? "First suspect part" : "Last suspect part"}
              <input
                type={by === "time" ? "datetime-local" : "text"}
                value={value[k]}
                maxLength={64}
                placeholder={by === "serial" ? "Serial number" : undefined}
                onChange={(e) => change(k, e.target.value)}
                className={`pt-field type-body ${by === "serial" ? "font-mono" : ""}`}
              />
            </label>
          ))}
          <label className={`${label} sm:col-span-2`}>
            Why this range? It goes into D3.
            <textarea value={reason} onChange={(e) => setReason(e.target.value)} rows={3} maxLength={500} placeholder="e.g. Coolant tank was topped up with the wrong mix on 18 Nov" className="pt-field type-body" />
          </label>
        </fieldset>
      </Cols>
      {range && (
        <>
          <Numbers range={range} />
          <Where range={range} />
        </>
      )}
    </StepPage>
  );
}
