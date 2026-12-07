"use client";

import { CircleCheck, TriangleAlert } from "lucide-react";
import { useState } from "react";

import { buttonClass } from "../button-styles";
import { NumberField, parseField } from "./number-field";
import { PlaygroundShell, Stat } from "./shell";

/** Cp / Cpk playground: press force on ST20. Histogram is the normal curve for μ, σ sampled in
 *  11 bins on a fixed 34–46 kN axis, with LSL/USL and the mean marked. */
const EXAMPLE = { mean: "41.2", sd: "0.9", lsl: "36.0", usl: "44.0" };
type Key = keyof typeof EXAMPLE;
const AX_MIN = 34;
const PX = 52;
const X0 = 24;
const xOf = (kN: number) => X0 + (Math.max(AX_MIN, Math.min(46, kN)) - AX_MIN) * PX;

export function Cpk() {
  const [v, setV] = useState(EXAMPLE);
  const set = (k: Key) => (val: string) => setV((s) => ({ ...s, [k]: val }));
  const mean = parseField(v.mean, -1e9);
  const sd = parseField(v.sd, 0);
  const lsl = parseField(v.lsl, -1e9);
  const usl = parseField(v.usl, -1e9);
  const err: Partial<Record<Key, string>> = { mean: mean.error, sd: sd.error ?? (sd.n === 0 ? "Enter more than 0." : undefined), lsl: lsl.error, usl: usl.error };
  if (lsl.n !== null && usl.n !== null && usl.n <= lsl.n) err.usl = "USL must be above LSL.";
  const k =
    !Object.values(err).some(Boolean) && mean.n !== null && sd.n !== null && lsl.n !== null && usl.n !== null
      ? { m: mean.n, s: sd.n, l: lsl.n, u: usl.n }
      : null;
  const valid = k !== null;

  const cp = k ? (k.u - k.l) / (6 * k.s) : null;
  const cpk = k ? Math.min(k.u - k.m, k.m - k.l) / (3 * k.s) : null;
  const fmt = (n: number | null) => (n === null ? "—" : n.toFixed(2));

  // 11 bins of 1 kN centred on the mean, peak 110 px.
  const bins = k
    ? Array.from({ length: 11 }, (_, i) => {
        const c = k.m + (i - 5);
        const h = Math.exp(-((c - k.m) ** 2) / (2 * k.s ** 2));
        return { x: xOf(c) - 12, h: h * 110 };
      })
    : [];

  const verdict =
    cpk === null || cp === null || !k
      ? null
      : cpk >= 1.33
        ? { ok: true, text: `Cpk ${fmt(cpk)} meets 1.33. The process is capable and well centred.` }
        : cp >= 1.33
          ? { ok: false, text: `Cpk ${fmt(cpk)} is below 1.33. The spread fits, but the process sits close to the ${k.u - k.m < k.m - k.l ? "upper" : "lower"} limit. Centre it first.` }
          : { ok: false, text: `Cp ${fmt(cp)} is below 1.33: the spread is too wide for the tolerance. Reduce variation first.` };

  return (
    <PlaygroundShell kind="Cpk" title="See how centring and spread change Cp and Cpk" caption="Figure 3 · Press force on ST20 against the customer's limits." wide>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <NumberField label="Mean (μ)" unit="kN" value={v.mean} onChange={set("mean")} error={err.mean} />
        <NumberField label="Std deviation (σ)" unit="kN" value={v.sd} onChange={set("sd")} error={err.sd} />
        <NumberField label="LSL" unit="kN" value={v.lsl} onChange={set("lsl")} error={err.lsl} />
        <NumberField label="USL" unit="kN" value={v.usl} onChange={set("usl")} error={err.usl} />
      </div>
      <div className="overflow-x-auto rounded-button bg-sunken">
        <svg width={672} height={180} viewBox="0 0 672 180" role="img" aria-label={valid ? `Histogram of press force, mean ${v.mean} kN, limits ${v.lsl} to ${v.usl} kN` : "Histogram unavailable: check the inputs"}>
          {bins.map((b, i) => (
            <rect key={i} x={b.x} y={150 - b.h} width={24} height={b.h} rx={2} className="fill-fg-muted opacity-60 transition-all duration-base" />
          ))}
          <path d="M24 150 H648" strokeWidth={1} className="stroke-strong" />
          {Array.from({ length: 13 }, (_, i) => (
            <text key={i} x={X0 + i * PX} y={166} textAnchor="middle" fontSize={11} className="fill-fg-muted font-mono">
              {AX_MIN + i}
            </text>
          ))}
          <text x={648} y={178} textAnchor="end" fontSize={11} className="fill-fg-muted font-sans">
            press force, kN
          </text>
          {k
            ? [
                { at: k.l, label: `LSL ${v.lsl}`, dashed: true },
                { at: k.u, label: `USL ${v.usl}`, dashed: true },
                { at: k.m, label: `μ ${v.mean}`, dashed: false },
              ].map((m) => (
                <g key={m.label}>
                  <path d={`M${xOf(m.at)} 16 V150`} strokeWidth={m.dashed ? 1.5 : 2} strokeDasharray={m.dashed ? "4 4" : undefined} className={m.dashed ? "stroke-fg-secondary" : "stroke-accent-fg"} />
                  <text x={xOf(m.at) + 4} y={14} fontSize={11} className={`font-mono ${m.dashed ? "fill-fg-secondary" : "fill-accent-fg"}`}>
                    {m.label}
                  </text>
                </g>
              ))
            : null}
        </svg>
      </div>
      <div className="flex flex-wrap gap-4" aria-live="polite">
        <Stat label="Cp = (USL − LSL) ÷ 6σ" value={fmt(cp)} />
        <Stat label="Cpk = min(USL − μ, μ − LSL) ÷ 3σ" value={fmt(cpk)} tone={cpk === null ? undefined : cpk >= 1.33 ? "success" : "danger"} />
      </div>
      {k ? (
        <p className="!m-0 type-docs-code text-fg-muted">
          Cp = ({v.usl} − {v.lsl}) ÷ (6 × {v.sd}) = {fmt(cp)} · Cpk = min({fmt(k.u - k.m)}, {fmt(k.m - k.l)}) ÷ (3 × {v.sd}) = {fmt(cpk)}
        </p>
      ) : null}
      {verdict ? (
        <p
          className={`!m-0 flex items-start gap-2 rounded-button border px-4 py-3 type-docs-small ${
            verdict.ok ? "border-success-border bg-success-bg text-success-fg" : "border-warning-border bg-warning-bg text-warning-fg"
          }`}
        >
          {verdict.ok ? <CircleCheck aria-hidden size={16} strokeWidth={1.5} className="mt-0.5 shrink-0" /> : <TriangleAlert aria-hidden size={16} strokeWidth={1.5} className="mt-0.5 shrink-0" />}
          {verdict.text}
        </p>
      ) : null}
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={buttonClass("ghost")} onClick={() => setV(EXAMPLE)}>
          Reset to the example
        </button>
        <span className="type-docs-caption text-fg-muted">Sample data: press force on ST20. Many customers ask for Cpk ≥ 1.33.</span>
      </div>
    </PlaygroundShell>
  );
}
