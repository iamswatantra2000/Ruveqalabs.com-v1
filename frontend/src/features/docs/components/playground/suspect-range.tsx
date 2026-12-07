"use client";

import { CircleCheck, CircleX, OctagonX, TriangleAlert } from "lucide-react";
import { useRef, useState, type KeyboardEvent, type PointerEvent } from "react";

import { buttonClass } from "../button-styles";
import { PlaygroundShell, Stat } from "./shell";

/** Suspect-range playground (62:2 · Playground/SuspectRange). One night shift on ST20: 56
 *  brackets BR8010–BR8065, four of them cracked. Two thumbs (role=slider) set the start and stop
 *  points; counts update live; a missed defect is named. Geometry is the Figma 958-wide
 *  timeline expressed in percent so it scales. */
const N = 56;
const FIRST = 8010;
const DEFECTS = [14, 23, 31, 37];
const W = 958;
const xPct = (i: number) => ((24 + 16 * i) / W) * 100;
const serial = (i: number) => `BR${FIRST + i}`;
const time = (i: number) => {
  const m = 20 * 60 + 30 + Math.round((i * 540) / N);
  return `${String(Math.floor(m / 60) % 24).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
};
const DEFAULT = { start: 0, stop: N - 1 };
const GOOD = { start: 10, stop: 47 };

export function SuspectRange() {
  const [range, setRange] = useState(DEFAULT);
  const trackRef = useRef<HTMLDivElement>(null);
  const drag = useRef<"start" | "stop" | null>(null);

  const parts = range.stop - range.start + 1;
  const missed = DEFECTS.filter((d) => d < range.start || d > range.stop);
  const caught = DEFECTS.length - missed.length;

  const set = (which: "start" | "stop", i: number) =>
    setRange((r) => {
      const v = Math.max(0, Math.min(N - 1, i));
      return which === "start" ? { ...r, start: Math.min(v, r.stop) } : { ...r, stop: Math.max(v, r.start) };
    });

  const indexAt = (clientX: number) => {
    const el = trackRef.current;
    if (!el) return 0;
    const rect = el.getBoundingClientRect();
    const px = ((clientX - rect.left) / rect.width) * W;
    return Math.round((px - 28) / 16);
  };
  const onPointerDown = (which: "start" | "stop") => (e: PointerEvent<HTMLDivElement>) => {
    drag.current = which;
    e.currentTarget.setPointerCapture(e.pointerId);
    e.currentTarget.focus();
  };
  const onPointerMove = (e: PointerEvent<HTMLDivElement>) => {
    if (drag.current) set(drag.current, indexAt(e.clientX));
  };
  const onPointerUp = () => {
    drag.current = null;
  };
  const onKey = (which: "start" | "stop") => (e: KeyboardEvent) => {
    const cur = range[which];
    const step = e.shiftKey ? 10 : 1;
    const to =
      e.key === "ArrowRight" || e.key === "ArrowUp" ? cur + step
      : e.key === "ArrowLeft" || e.key === "ArrowDown" ? cur - step
      : e.key === "PageUp" ? cur + 10
      : e.key === "PageDown" ? cur - 10
      : e.key === "Home" ? 0
      : e.key === "End" ? N - 1
      : null;
    if (to === null) return;
    e.preventDefault();
    set(which, to);
  };

  const thumb = (which: "start" | "stop") => {
    const i = range[which];
    const left = xPct(i) + (which === "start" ? -4 / W * 100 : 12 / W * 100);
    return (
      <div className="pointer-events-none absolute inset-0 transition-transform duration-fast ease-docs-out" style={{ transform: `translateX(${left}%)` }}>
        <span aria-hidden className="absolute top-10 left-0 h-12 w-0.75 -translate-x-1/2 rounded-full bg-accent-bg" />
        <div
          role="slider"
          tabIndex={0}
          aria-label={which === "start" ? "Start point" : "Stop point"}
          aria-valuemin={0}
          aria-valuemax={N - 1}
          aria-valuenow={i}
          aria-valuetext={`Serial ${serial(i)}, ${time(i)}`}
          onKeyDown={onKey(which)}
          onPointerDown={onPointerDown(which)}
          onPointerMove={onPointerMove}
          onPointerUp={onPointerUp}
          onPointerCancel={onPointerUp}
          className="group pointer-events-auto absolute top-19 left-0 flex size-11 -translate-x-1/2 cursor-ew-resize touch-none items-start justify-center rounded-full pt-2 outline-none focus-visible:shadow-none [[data-density=floor]_&]:size-12"
        >
          <span className="size-4 rounded-full border-2 border-accent-bg bg-surface shadow-overlay group-focus-visible:shadow-focus" />
        </div>
        <span className={`absolute top-26.5 left-0 whitespace-nowrap type-docs-code text-fg-primary ${(which === "start" && i > 8) || (which === "stop" && i > N - 9) ? "-translate-x-full pr-2" : "pl-2"}`}>
          {which === "start" ? "Start" : "Stop"} {serial(i)}
        </span>
      </div>
    );
  };

  return (
    <PlaygroundShell
      kind="Suspect range"
      title="Set the start and stop point for one shift on ST20"
      caption={`Figure 2 · One night shift on ST20, ${serial(0)} to ${serial(N - 1)}. Drag Start and Stop to set the suspect range.`}
      wide
    >
      <div className="overflow-x-auto">
        <div ref={trackRef} className="relative h-38 min-w-140 overflow-hidden rounded-button bg-sunken">
          {/* Range band */}
          <span
            aria-hidden
            className="absolute top-11 left-0 h-10 w-full origin-left bg-accent-subtle transition-transform duration-fast ease-docs-out"
            style={{ transform: `translateX(${xPct(range.start) - (4 / W) * 100}%) scaleX(${(xPct(range.stop) - xPct(range.start) + (16 / W) * 100) / 100})` }}
          />
          {/* Event markers */}
          {[
            [10, "21:55 · Die change"],
            [48, "04:10 · Fix in place"],
          ].map(([i, label]) => (
            <span key={label} aria-hidden className="absolute top-2 h-24 border-l border-dashed border-strong" style={{ left: `${((i === 10 ? 180 : 788) / W) * 100}%` }}>
              <span className={`absolute top-0 whitespace-nowrap type-docs-caption text-fg-muted ${i === 10 ? "left-1.5" : "right-1.5"}`}>{label}</span>
            </span>
          ))}
          {/* Parts */}
          <ol aria-label={`${N} parts, ${DEFECTS.length} defective`} className="absolute inset-0 m-0 list-none p-0">
            {Array.from({ length: N }, (_, i) => {
              const inRange = i >= range.start && i <= range.stop;
              const bad = DEFECTS.includes(i);
              const isMissed = bad && !inRange;
              return (
                <li key={i} className="absolute top-13 m-0 h-6" style={{ left: `${xPct(i)}%`, width: `${(8 / W) * 100}%` }}>
                  <span
                    className={`block size-full rounded-[2px] transition-colors duration-fast ${
                      bad ? "bg-danger-solid" : inRange ? "bg-accent-bg" : "bg-strong"
                    } ${isMissed ? "outline-2 outline-offset-2 outline-danger-fg" : ""}`}
                  />
                  {bad ? <CircleX aria-hidden size={12} strokeWidth={2} className="absolute -top-5.5 left-1/2 -translate-x-1/2 text-danger-fg" /> : null}
                  <span className="sr-only">
                    {serial(i)}
                    {bad ? ", defective" : ""}
                    {inRange ? ", in range" : ""}
                  </span>
                </li>
              );
            })}
          </ol>
          {thumb("start")}
          {thumb("stop")}
          <span className="absolute top-32 left-[2.5%] type-docs-caption text-fg-muted">20:30</span>
          <span className="absolute top-32 right-[2.5%] type-docs-caption text-fg-muted">05:30</span>
        </div>
      </div>

      <div className="flex flex-wrap gap-4" aria-live="polite">
        <Stat label="Parts to block and sort" value={parts} />
        <Stat
          label="Defective parts caught"
          tone={missed.length ? "danger" : "success"}
          value={
            <span className="inline-flex items-center gap-2">
              {caught} of {DEFECTS.length}
              {missed.length ? (
                <span className="inline-flex items-center gap-1 type-docs-small-strong">
                  <OctagonX aria-hidden size={16} strokeWidth={1.5} />
                  {missed.length === 1 ? "One missed" : `${missed.length} missed`}
                </span>
              ) : (
                <CircleCheck aria-hidden size={18} strokeWidth={1.5} />
              )}
            </span>
          }
        />
      </div>
      {missed.length ? (
        <p role="alert" className="!m-0 flex items-start gap-2 rounded-button border border-danger-border bg-danger-bg px-4 py-3 type-docs-small text-danger-fg">
          <TriangleAlert aria-hidden size={16} strokeWidth={1.5} className="mt-0.5 shrink-0" />
          {missed.length === 1
            ? `Serial ${serial(missed[0] ?? 0)} is outside your range and could reach the customer.`
            : `Serials ${missed.map(serial).join(", ")} are outside your range and could reach the customer.`}
        </p>
      ) : null}

      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={buttonClass("secondary")} onClick={() => setRange(GOOD)}>
          Show a good range
        </button>
        <button type="button" className={buttonClass("ghost")} onClick={() => setRange(DEFAULT)}>
          Reset
        </button>
        <ul className="ml-auto flex list-none flex-wrap gap-4 pl-0 [&>li]:mt-0 type-docs-caption text-fg-muted" aria-label="Legend">
          <li className="flex items-center gap-1.5">
            <span aria-hidden className="h-3 w-1.5 rounded-[2px] bg-strong" /> Part
          </li>
          <li className="flex items-center gap-1.5">
            <span aria-hidden className="h-3 w-1.5 rounded-[2px] bg-accent-bg" /> In your range
          </li>
          <li className="flex items-center gap-1.5">
            <span aria-hidden className="h-3 w-1.5 rounded-[2px] bg-danger-solid" /> Defective
          </li>
        </ul>
      </div>
    </PlaygroundShell>
  );
}
