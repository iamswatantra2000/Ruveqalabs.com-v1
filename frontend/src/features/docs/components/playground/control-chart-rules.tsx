"use client";

import { Check, TriangleAlert } from "lucide-react";
import { useState, type KeyboardEvent } from "react";

import { buttonClass } from "../button-styles";
import { PlaygroundShell } from "./shell";

/** Control-chart rules playground: 20 samples of press force on ST20 against UCL / CL / LCL.
 *  Every point is a slider (Tab to it, ↑ ↓ to move it, Shift for bigger steps); three run rules
 *  are checked live and the points that fire a rule get a warning ring. */
const DEFAULT = [40.8, 41.3, 40.5, 41.6, 40.9, 41.2, 40.4, 41.8, 40.7, 41.1, 41.5, 40.6, 41.0, 41.1, 41.4, 40.9, 41.7, 40.8, 41.2, 40.6];
const UCL = 43.7;
const CL = 41.0;
const LCL = 38.3;
const PX = 28.52;
const MIN = 36.6;
const MAX = 45.4;
const yOf = (v: number) => 128 - (v - CL) * PX;
const xOf = (i: number) => 64 + 30 * i;

type Rule = { id: number; text: string; points: number[] };

function checkRules(vs: number[]): Rule[] {
  const r1 = vs.flatMap((v, i) => (v > UCL || v < LCL ? [i] : []));
  const r2: number[] = [];
  for (let i = 0; i + 8 <= vs.length; i++) {
    const run = vs.slice(i, i + 8);
    if (run.every((v) => v > CL) || run.every((v) => v < CL)) for (let j = i; j < i + 8; j++) if (!r2.includes(j)) r2.push(j);
  }
  const r3: number[] = [];
  for (let i = 0; i + 6 <= vs.length; i++) {
    const run = vs.slice(i, i + 6);
    const diffs = run.slice(1).map((v, j) => v - (run[j] ?? v));
    if (diffs.every((d) => d > 0) || diffs.every((d) => d < 0)) for (let j = i; j < i + 6; j++) if (!r3.includes(j)) r3.push(j);
  }
  return [
    { id: 1, text: "One point beyond a control limit", points: r1 },
    { id: 2, text: "Eight points in a row on one side of the centre line", points: r2 },
    { id: 3, text: "Six points in a row steadily rising or falling", points: r3 },
  ];
}

export function ControlChartRules() {
  const [vs, setVs] = useState(DEFAULT);
  const rules = checkRules(vs);
  const fired = rules.filter((r) => r.points.length);
  const flagged = new Set(fired.flatMap((r) => r.points));

  const move = (i: number) => (e: KeyboardEvent) => {
    const step = e.shiftKey ? 0.5 : 0.1;
    const d = e.key === "ArrowUp" || e.key === "ArrowRight" ? step : e.key === "ArrowDown" || e.key === "ArrowLeft" ? -step : 0;
    if (!d) return;
    e.preventDefault();
    setVs((cur) => cur.map((v, j) => (j === i ? Math.round(Math.max(MIN, Math.min(MAX, v + d)) * 10) / 10 : v)));
  };

  const line = (v: number, label: string, dashed: boolean) => (
    <g>
      <path d={`M48 ${yOf(v)} H656`} strokeWidth={1} strokeDasharray={dashed ? "4 4" : undefined} className={dashed ? "stroke-fg-muted" : "stroke-strong"} />
      <text x={44} y={yOf(v) + 4} textAnchor="end" fontSize={11} className="fill-fg-muted font-mono">
        {label}
      </text>
    </g>
  );

  return (
    <PlaygroundShell kind="Control chart" title="Move the points and see which rule fires" caption="Figure 3 · Press force on ST20, one sample every 30 minutes." wide>
      <div className="overflow-x-auto rounded-button bg-sunken">
        <svg width={672} height={260} viewBox="0 0 672 260" aria-label="Control chart of press force" role="group">
          {line(UCL, `UCL ${UCL}`, true)}
          {line(CL, `CL ${CL.toFixed(1)}`, false)}
          {line(LCL, `LCL ${LCL}`, true)}
          <path d={vs.map((v, i) => `${i ? "L" : "M"}${xOf(i)} ${yOf(v)}`).join(" ")} strokeWidth={1.5} className="stroke-accent-fg" fill="none" />
          {vs.map((v, i) => {
            const warn = flagged.has(i);
            return (
              <g
                key={i}
                role="slider"
                tabIndex={0}
                aria-label={`Sample ${i + 1}`}
                aria-valuemin={MIN}
                aria-valuemax={MAX}
                aria-valuenow={v}
                aria-valuetext={`${v.toFixed(1)} kN${warn ? ", fires a rule" : ""}`}
                onKeyDown={move(i)}
                className="group cursor-ns-resize outline-none"
              >
                <circle cx={xOf(i)} cy={yOf(v)} r={14} className="fill-transparent" />
                <circle cx={xOf(i)} cy={yOf(v)} r={9} strokeWidth={2} className={`fill-none ${warn ? "stroke-warning-fg" : "stroke-transparent"}`} />
                <circle cx={xOf(i)} cy={yOf(v)} r={12} strokeWidth={2} className="fill-none stroke-transparent group-focus-visible:stroke-focus-ring" />
                <circle cx={xOf(i)} cy={yOf(v)} r={4.5} className={warn ? "fill-warning-fg" : "fill-accent-fg"} />
              </g>
            );
          })}
        </svg>
      </div>
      <div aria-live="polite" className="flex flex-col gap-3">
        {fired.map((r) => (
          <p key={r.id} className="!m-0 flex items-start gap-2 rounded-button border border-warning-border bg-warning-bg px-4 py-3 type-docs-small text-warning-fg">
            <TriangleAlert aria-hidden size={16} strokeWidth={1.5} className="mt-0.5 shrink-0" />
            Rule {r.id} fired: {r.text.toLowerCase()} (samples {r.points.map((p) => p + 1).join(", ")}).
          </p>
        ))}
      </div>
      <div className="flex flex-col gap-2">
        <p className="!m-0 type-label text-fg-muted">Rules checked</p>
        <ul className="flex list-none flex-col gap-1.5 pl-0 [&>li]:mt-0">
          {rules.map((r) => (
            <li key={r.id} className={`flex items-center gap-2 type-docs-small ${r.points.length ? "text-warning-fg" : "text-fg-secondary"}`}>
              {r.points.length ? <TriangleAlert aria-hidden size={14} strokeWidth={1.5} /> : <Check aria-hidden size={14} strokeWidth={1.5} className="text-success-fg" />}
              Rule {r.id} · {r.text}
              {r.points.length ? " (fired)" : ""}
            </li>
          ))}
        </ul>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={buttonClass("ghost")} onClick={() => setVs(DEFAULT)}>
          Reset the points
        </button>
        <span className="type-docs-caption text-fg-muted">Sample data: press force on ST20, 20 samples. Keyboard: Tab to a point, ↑ ↓ to move it.</span>
      </div>
    </PlaygroundShell>
  );
}
