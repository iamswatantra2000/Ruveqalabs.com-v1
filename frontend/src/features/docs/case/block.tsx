"use client";

import { useState } from "react";

import { Bracket, Instruction, type PartKind, Result } from "./parts";

const PARTS = 36;
const CHANGE = 14; // first part after the die change, 21:55
const MORNING = 21; // first part of the 06:00 shift
const RETURNED = new Set([14, 15, 17, 19, 22]);
const at = (i: number) => `${(i / PARTS) * 100}%`;

/** The drawing is not to scale, so a count is shown only where the demo data gives one:
 *  serials 0047812 to 0049057 (1,246), of which 0047812 to 0048233 (422) were made before 06:00. */
function outcome(from: number): { tone: "success" | "warning"; title: string; body: string } {
  if (from === CHANGE) return { tone: "success", title: "You found it. 1,246 parts are blocked.", body: "They were all made after the die change. Parts made before it can still ship." };
  if (from < CHANGE) return { tone: "warning", title: "You blocked good parts too.", body: "Parts made before the die change aren’t part of this problem. Try further right." };
  if (from === MORNING) return { tone: "warning", title: "422 parts slipped past.", body: "You started at the morning shift. The cracks began earlier, so those parts can still reach the customer. Try further left." };
  return { tone: "warning", title: "Some parts slipped past.", body: "The cracks began earlier, so those parts can still reach the customer. Try further left." };
}

/** Step 2: choose where blocking starts. A native range input does the dragging, so touch,
 *  mouse and arrow keys all work; its 44 px thumb is centred on the drawn line. */
export function Block() {
  const [from, setFrom] = useState(MORNING);
  const { tone, title, body } = outcome(from);
  const kind = (i: number): PartKind => (RETURNED.has(i) ? "returned" : i >= from ? "suspect" : i >= CHANGE ? "missed" : "safe");
  const legend: [PartKind, string][] = [["returned", "Sent back"], ["suspect", "Blocked"]];
  if (from > CHANGE) legend.push(["missed", "Missed"]);

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Instruction>Drag the line to where you would start blocking.</Instruction>
        <ul className="flex gap-5">
          {legend.map(([k, label]) => (
            <li key={k} className="flex items-center gap-2 type-docs-caption text-fg-secondary">
              <Bracket kind={k} className="w-3.5" />
              {label}
            </li>
          ))}
        </ul>
      </div>

      <div className="relative h-[164px]">
        <div aria-hidden className="absolute top-10 right-0 h-20 rounded-r-xl bg-accent-subtle transition-[left] duration-fast ease-docs-out motion-reduce:transition-none" style={{ left: at(from) }} />
        <div aria-hidden className="absolute inset-x-0 top-10 flex h-20 items-center">
          {Array.from({ length: PARTS }, (_, i) => (
            <span key={i} className="flex min-w-0 flex-1 justify-center">
              <Bracket kind={kind(i)} className="w-5 max-w-[80%] shrink!" />
            </span>
          ))}
        </div>
        <input
          type="range"
          min={0}
          max={PARTS}
          step={1}
          value={from}
          onChange={(e) => setFrom(Math.min(PARTS - 3, Math.max(3, Number(e.target.value))))}
          aria-label="Where blocking starts"
          aria-valuetext={from === CHANGE ? "At the die change, 21:55" : from === MORNING ? "At the morning shift, 06:00" : from < CHANGE ? "Before the die change" : from < MORNING ? "Between the die change and the morning shift" : "After the morning shift started"}
          className="docs-drag peer absolute top-0 -left-[22px] z-10 h-[126px] w-[calc(100%+44px)]"
        />
        <div
          aria-hidden
          className="pointer-events-none absolute top-0 flex h-[126px] -translate-x-1/2 flex-col items-center rounded-full transition-[left] duration-fast ease-docs-out motion-reduce:transition-none peer-focus-visible:[&>span:first-child]:ring-2 peer-focus-visible:[&>span:first-child]:ring-focus-ring peer-focus-visible:[&>span:first-child]:ring-offset-2 peer-focus-visible:[&>span:first-child]:ring-offset-canvas"
          style={{ left: at(from) }}
        >
          <span className="rounded-full bg-accent-bg px-3 py-1.5 type-docs-caption whitespace-nowrap text-fg-on-accent">Block from here</span>
          <span className="mt-0.5 w-[3px] flex-1 rounded-full bg-accent-bg" />
        </div>
        <Tick i={CHANGE} strong>
          Die changed, 21:55
        </Tick>
        <Tick i={MORNING}>Morning shift, 06:00</Tick>
      </div>

      <Result tone={tone} title={title}>
        {body}
      </Result>
    </>
  );
}

function Tick({ i, strong, children }: { i: number; strong?: boolean; children: string }) {
  return (
    <span className="absolute top-[128px] flex w-[90px] -translate-x-1/2 flex-col items-center gap-1 lg:w-auto" style={{ left: at(i) }}>
      <span aria-hidden className="h-2 w-px bg-strong" />
      <span className={`text-center type-docs-caption lg:whitespace-nowrap ${strong ? "text-fg-primary" : "text-fg-secondary"}`}>{children}</span>
    </span>
  );
}
