"use client";

import { useState, type ReactNode } from "react";

import { buttonClass } from "../button-styles";
import { NumberField, parseField } from "./number-field";
import { PlaygroundShell } from "./shell";

/** OEE playground: Availability × Performance × Quality for one 8-hour shift on Line 3. */
const EXAMPLE = { planned: "480", run: "420", cycle: "0.8", total: "470", good: "451" };
type Key = keyof typeof EXAMPLE;
const pct = (n: number | null) => (n === null ? "—" : `${(n * 100).toFixed(1)}%`);

export function Oee() {
  const [v, setV] = useState(EXAMPLE);
  const f = Object.fromEntries((Object.keys(EXAMPLE) as Key[]).map((k) => [k, parseField(v[k], 0)])) as Record<Key, ReturnType<typeof parseField>>;
  const err: Partial<Record<Key, string>> = {};
  for (const k of Object.keys(f) as Key[]) if (f[k].error) err[k] = f[k].error;
  const { planned, run, cycle, total, good } = { planned: f.planned.n, run: f.run.n, cycle: f.cycle.n, total: f.total.n, good: f.good.n };
  if (planned !== null && run !== null && run > planned) err.run = "Run time can't be more than planned time.";
  if (total !== null && good !== null && good > total) err.good = "Good parts can't be more than total parts.";

  const bad = (...k: Key[]) => k.some((key) => err[key]);
  const a = !bad("planned", "run") && planned && run !== null ? run / planned : null;
  const p = !bad("run", "cycle", "total") && run && cycle !== null && total !== null ? (cycle * total) / run : null;
  const q = !bad("total", "good") && total && good !== null ? good / total : null;
  const oee = a !== null && p !== null && q !== null ? a * p * q : null;
  const set = (k: Key) => (val: string) => setV((s) => ({ ...s, [k]: val }));

  const card = (title: string, result: number | null, formula: string, worked: string, fields: ReactNode) => (
    <div className="flex min-w-52 flex-1 flex-col gap-3 rounded-button border border-subtle bg-canvas p-4">
      <p className="!m-0 type-docs-small-strong text-fg-primary">{title}</p>
      {fields}
      <p className="!m-0 type-docs-stat text-fg-primary">{pct(result)}</p>
      <p className="!m-0 type-docs-code text-fg-muted">
        {formula}
        <br />= {worked}
      </p>
    </div>
  );

  return (
    <PlaygroundShell kind="OEE" title="Work out OEE from one shift" caption="Figure 2 · OEE is the three factors multiplied together." wide>
      <div className="flex flex-wrap gap-4">
        {card(
          "Availability",
          a,
          "Run time ÷ planned time",
          `${v.run} ÷ ${v.planned}`,
          <>
            <NumberField label="Planned time" unit="min" value={v.planned} onChange={set("planned")} error={err.planned} />
            <NumberField label="Run time" unit="min" value={v.run} onChange={set("run")} error={err.run} />
          </>,
        )}
        {card(
          "Performance",
          p,
          "Ideal cycle × total ÷ run time",
          `${v.cycle} × ${v.total} ÷ ${v.run}`,
          <>
            <NumberField label="Ideal cycle time" unit="min" value={v.cycle} onChange={set("cycle")} error={err.cycle} />
            <NumberField label="Total parts" value={v.total} onChange={set("total")} error={err.total} />
          </>,
        )}
        {card(
          "Quality",
          q,
          "Good parts ÷ total parts",
          `${v.good} ÷ ${v.total}`,
          <>
            <NumberField label="Good parts" value={v.good} onChange={set("good")} error={err.good} />
            <p className="!m-0 type-docs-caption text-fg-muted">Total parts: {v.total} (same as Performance)</p>
          </>,
        )}
      </div>
      <div className="flex flex-wrap items-center gap-4 rounded-button border border-default bg-raised p-4" aria-live="polite">
        <p className="!m-0 flex-1 type-docs-code text-fg-secondary">
          OEE = Availability × Performance × Quality
          <br />= {pct(a)} × {pct(p)} × {pct(q)}
        </p>
        <p className="!m-0 font-display text-[40px] leading-[46px] font-semibold text-fg-primary">{pct(oee)}</p>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={buttonClass("ghost")} onClick={() => setV(EXAMPLE)}>
          Reset to the example
        </button>
        <span className="type-docs-caption text-fg-muted">Sample data: one 8-hour shift on Line 3.</span>
      </div>
    </PlaygroundShell>
  );
}
