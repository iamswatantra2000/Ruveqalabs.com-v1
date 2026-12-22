"use client";

import { ArrowRight, Pause } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { Tag } from "@/features/ncr/flow-ui";
import type { StudioChange, StudioCompare, StudioSide } from "@/lib/api/types";
import { day, dayTime } from "@/lib/plant-time";

const n = (x: number) => x.toLocaleString("en-US");

/** Both versions as two lines over the same weeks. A stopped station is a line that ends early,
 *  so the result is clear before any reading. */
function Track({ side, c }: { side: StudioSide; c: StudioCompare }) {
  const [from, to] = [Date.parse(c.past_parts!.first_at), Date.parse(c.past_parts!.last_at)];
  const place = (at: string) => (to === from ? 50 : ((Date.parse(at) - from) / (to - from)) * 100);
  const end = side.stopped ? Math.max(1.5, place(side.stopped.at)) : 100;
  const holds = side.hold_count;
  return (
    <li className="grid grid-cols-[96px_minmax(0,1fr)_104px] items-center gap-5">
      <span className="type-body-sm font-semibold text-fg-primary">{side.label}</span>
      <span className="relative h-9">
        <span aria-hidden className="absolute inset-x-0 top-1/2 -translate-y-1/2 border-t-[5px] border-dotted border-default" />
        <span aria-hidden className="absolute top-1/2 left-0 h-1.5 -translate-y-1/2 rounded-full bg-accent-bg" style={{ width: `${end}%` }} />
        {side.holds.map((h) => (
          <span key={h.serial + h.at} title={`Held at part ${h.serial}, ${dayTime(h.at, c.time_zone)}`} className="absolute top-1/2 size-4 -translate-1/2 rounded-full border-[3px] border-accent-bg bg-canvas" style={{ left: `${place(h.at)}%` }} />
        ))}
        {side.stopped ? (
          <>
            <span aria-hidden className="absolute top-1/2 flex size-6 -translate-1/2 items-center justify-center rounded-full bg-[var(--warning-fg)] text-[var(--bg-canvas)]" style={{ left: `${end}%` }}>
              <Pause size={12} strokeWidth={3} />
            </span>
            <span className="absolute bottom-[26px] type-body-sm font-semibold whitespace-nowrap text-warning-fg" style={end < 60 ? { left: `calc(${end}% + 18px)` } : { right: `calc(${100 - end}% + 18px)` }}>
              Stops {dayTime(side.stopped.at, c.time_zone)}, and never starts again
            </span>
          </>
        ) : (
          <span aria-hidden className="absolute top-1/2 right-0 size-5 translate-x-1/2 -translate-y-1/2 rounded-full bg-accent-bg" />
        )}
      </span>
      <span className="tnum flex flex-col type-body-sm text-fg-secondary">
        {n(side.made ?? 0)} parts
        {holds > 0 && <span className="type-caption text-fg-muted">holds {holds === 1 ? "once" : `${n(holds)} times`}</span>}
      </span>
    </li>
  );
}

const CHIP = {
  stops: { tone: "warning", text: "! Not the same" },
  different: { tone: "warning", text: "! Not the same" },
  to_check: { tone: "warning", text: "! Same on these parts, with something to check" },
  same: { tone: "success", text: "✓ Same result" },
  no_parts: { tone: "neutral", text: "Not tried on past parts yet" },
} as const;

/** What changed between two versions, and what it does (Figma "8 to 10 · Compare"). One change at
 *  a time on the right, the one with the biggest effect first. */
export function CompareResult({ c }: { c: StudioCompare }) {
  const [at, setAt] = useState(0);
  const change = c.changes[at];
  const chip = CHIP[c.verdict];
  const q = `before=${c.before.version.id}&after=${c.after.version.id}`;
  const choose = `/studio/stations/${c.process_id}/compare?${q}&choose=1`;

  return (
    <div className="flex flex-col gap-10">
      <header className="flex flex-wrap items-start justify-between gap-x-8 gap-y-5">
        <div className="flex min-w-0 flex-col gap-2.5">
          <span className="flex flex-wrap items-center gap-2">
            <Tag tone={chip.tone}>{chip.text}</Tag>
            <Tag>{c.before.label === "Before" ? `${c.before.version.file_name} → ${c.after.version.file_name}` : `${c.before.label} → ${c.after.label}`}</Tag>
          </span>
          <h1 className="st-title text-balance text-fg-primary">{c.title}</h1>
          {c.past_parts && (
            <p className="type-body-sm text-fg-secondary">
              The same {n(c.past_parts.parts)} past parts, run through both versions. Rework is done by people, so it was left out.
            </p>
          )}
        </div>
        <div className="flex shrink-0 items-center gap-3">
          <Link href={choose} className="pt-btn pt-btn-ghost pt-btn-sm">
            Change versions
          </Link>
          {c.past_parts && (
            <a href={`/api/studio/stations/${c.process_id}/compare.csv?${q}`} download className="pt-btn pt-btn-primary pt-btn-sm">
              Download every part
            </a>
          )}
        </div>
      </header>

      {c.past_parts ? (
        <section aria-label="Both versions on past parts">
          <ul className="flex flex-col gap-5">
            <Track side={c.before} c={c} />
            <Track side={c.after} c={c} />
          </ul>
          <p aria-hidden className="mt-1 grid grid-cols-[96px_minmax(0,1fr)_104px] gap-5 type-caption text-fg-muted">
            <span className="col-start-2 flex justify-between">
              <span>{day(c.past_parts.first_at, c.time_zone)}</span>
              <span>{day(c.past_parts.last_at, c.time_zone)}</span>
            </span>
          </p>
        </section>
      ) : (
        <section className="flex flex-wrap items-center justify-between gap-5 rounded-[16px] bg-sunken px-6 py-5">
          <p className="st-body text-fg-primary">Load past parts to see what these changes would have done at the station.</p>
          <Link href={choose} className="pt-btn pt-btn-primary pt-btn-sm">
            Load past parts
          </Link>
        </section>
      )}

      {c.to_check.length > 0 && (
        <section aria-labelledby="check" className="rounded-[16px] border border-warning-border bg-warning-bg px-6 py-5">
          <h2 id="check" className="st-heading text-warning-fg">
            {c.to_check.length === 1 ? "One thing to check yourself" : `${c.to_check.length} things to check yourself`}
          </h2>
          <ul className="mt-2 flex flex-col gap-2 st-body text-fg-primary">
            {c.to_check.map((x) => (
              <li key={x}>{x}</li>
            ))}
          </ul>
        </section>
      )}

      {c.changes.length === 0 ? (
        <p className="border-t border-default pt-8 st-body text-fg-secondary">The two versions do exactly the same. Only the file, the version number or names inside the MES can differ.</p>
      ) : (
        <div className="grid gap-x-12 gap-y-6 border-t border-default pt-8 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
          <section aria-labelledby="changed" className="flex flex-col gap-4">
            <h2 id="changed" className="st-heading text-fg-primary">
              What changed
            </h2>
            <ul className="flex flex-col gap-3">
              {c.changes.map((x, i) => (
                <li key={x.title + x.step_id}>
                  <button type="button" aria-pressed={i === at} aria-controls="change" className="st-change" onClick={() => setAt(i)}>
                    <span className="st-body font-semibold text-fg-primary">{x.title}</span>
                    {x.effect && <span className={`type-body-sm ${x.tone === "stops" ? "font-semibold text-warning-fg" : "text-fg-secondary"}`}>{x.effect}</span>}
                  </button>
                </li>
              ))}
            </ul>
          </section>
          {change && <ChangePanel key={at} x={change} c={c} />}
        </div>
      )}
      {c.past_parts && c.verdict !== "stops" && (
        <p className="max-w-3xl type-body-sm text-fg-muted">This covers the {n(c.past_parts.parts)} parts above. It doesn&apos;t cover cases that never happened in that time, or work done by people.</p>
      )}
    </div>
  );
}

function ChangePanel({ x, c }: { x: StudioChange; c: StudioCompare }) {
  const version = x.side === "before" ? c.before.version : c.after.version;
  const reading = x.parts[0] ? Object.keys(x.parts[0].readings)[0]! : "";
  const result = (ok: boolean | null) => (ok === null ? "–" : ok ? <Tag tone="success">✓ Pass</Tag> : <Tag tone="warning">× Fail</Tag>);
  return (
    <section id="change" aria-live="polite" className="flex min-w-0 flex-col gap-6 lg:pt-10">
      {(x.before || x.after) && (
        <dl className="grid grid-cols-[96px_minmax(0,1fr)] gap-x-4 gap-y-2.5 st-body">
          <dt className="text-fg-muted">{c.before.label}</dt>
          <dd className="break-words text-fg-primary">{x.before ?? "Not there"}</dd>
          <dt className="text-fg-muted">{c.after.label}</dt>
          <dd className="break-words text-fg-primary">{x.after ?? "Not there"}</dd>
        </dl>
      )}
      {x.tone === "stops" && c.why && <p className="st-body text-fg-primary">{c.why}</p>}
      {x.tone === "stops" && c.fix.length > 0 && (
        <div className="flex flex-col gap-1.5 rounded-[12px] bg-sunken px-5 py-4">
          <h3 className="type-body-sm font-semibold text-fg-primary">What to change in your MES</h3>
          <ul className="flex flex-col gap-1 type-body-sm text-fg-primary">
            {c.fix.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </div>
      )}
      {x.parts.length > 0 && (
        <div className="flex flex-col gap-3">
          <table className="w-full text-left type-body-sm">
            <thead className="text-fg-muted">
              <tr className="border-b border-default [&>th]:py-2.5 [&>th]:pr-4 [&>th]:font-normal">
                <th scope="col">Part</th>
                <th scope="col">{reading}</th>
                <th scope="col">{c.before.label}</th>
                <th scope="col">{c.after.label}</th>
              </tr>
            </thead>
            <tbody>
              {x.parts.map((p) => (
                <tr key={p.serial + p.at} className="border-b border-subtle [&>*]:py-2.5 [&>*]:pr-4">
                  <th scope="row" title={dayTime(p.at, c.time_zone)} className="tnum font-semibold text-fg-primary">
                    {p.serial}
                  </th>
                  <td className="tnum text-fg-primary">{p.readings[reading]}</td>
                  <td>{result(p.before)}</td>
                  <td>{result(p.after)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {x.parts_total > x.parts.length && <p className="type-body-sm text-fg-muted">The first {x.parts.length} of {n(x.parts_total)}. The download has them all.</p>}
        </div>
      )}
      {x.step_id && (
        <Link href={`/studio/stations/${c.process_id}?version=${version.id}&step=${encodeURIComponent(x.step_id)}`} className="flex min-h-11 items-center gap-2 self-start type-body-sm font-semibold text-accent-fg hover:underline">
          See this step in the picture <ArrowRight aria-hidden size={16} strokeWidth={2} />
        </Link>
      )}
    </section>
  );
}
