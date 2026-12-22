import type { Metadata } from "next";

import { Histogram, WeekBars } from "@/features/capability/charts";
import { chip, count, measurement, query, rowName, two, weeksFrom } from "@/features/capability/words";
import { Crumbs, Tag } from "@/features/ncr/flow-ui";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGetOr404 } from "@/lib/api/server";
import type { CapabilityDetail, CapabilityRow } from "@/lib/api/types";
import { day, dayTime } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Process capability" };

type Props = { params: Promise<{ id: string }>; searchParams: Promise<{ weeks?: string }> };

/** One measurement (Figma 60:1135, 60:1195): the colour and the sentence, where the parts fall
 *  against the limits, week by week, and each number written as its sum. */
export default async function Page({ params, searchParams }: Props) {
  const [{ id }, sp] = await Promise.all([params, searchParams]);
  const weeks = weeksFrom(sp.weeks);
  const d = await apiGetOr404<CapabilityDetail>(`/capability/${encodeURIComponent(id)}${query(weeks)}`);
  const r = d.row;
  const c = chip(r);
  const u = r.unit ? ` ${r.unit}` : "";
  const tz = d.time_zone;
  const numbered = r.cpk !== null;
  const title = numbered ? `${rowName(r)}: Cpk ${two(r.cpk!)}` : rowName(r);
  const since = `${count(r.parts)} parts, ${day(r.first_at, tz)} to ${day(r.last_at, tz)}.`;

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Process capability", href: `/quality/capability${query(weeks)}` }, { label: rowName(r) }]} />
          <div className="flex flex-wrap items-center gap-4">
            <h1 className="fl-h1 break-words text-fg-primary">{title}</h1>
            <Tag tone={c.tone} dot>
              {c.label}
            </Tag>
          </div>
          <p className="type-body text-fg-secondary">
            {r.says} {since}
          </p>
        </header>
        {d.change && (
          <p className="pt-rise w-fit rounded-[8px] bg-sunken px-4 py-2.5 type-body-sm text-fg-secondary">
            Tool {d.change.before ?? "unknown"} → {d.change.after ?? "unknown"} at {r.station} on {dayTime(d.change.at, tz)}.
            {d.change.before ? ` Worked out apart from ${d.change.before}${d.change.before_cpk !== null ? ` (Cpk ${two(d.change.before_cpk)})` : ""}.` : ""}
          </p>
        )}
        {numbered && (
          <>
            <section className="qi-card pt-rise pt-rise-2 flex flex-col gap-4 px-8 pb-7 pt-6">
              <h2 className="type-body font-semibold text-fg-primary">Where the parts fall</h2>
              <p className="type-body-sm text-fg-muted">
                Each bar is the parts in {binWidth(d)}
                {u}.{" "}
                {d.outside ? `Red bars are outside the limits: ${count(d.outside)} of ${count(r.parts)} parts.` : "No part was outside the limits."}
              </p>
              <Histogram d={d} />
            </section>
            <section className="qi-card pt-rise pt-rise-3 flex flex-col gap-4 px-8 pb-7 pt-6">
              <h2 className="type-body font-semibold text-fg-primary">Week by week</h2>
              <p className="type-body-sm text-fg-muted">{weekWords(d)}</p>
              <WeekBars d={d} />
            </section>
            <section className="qi-card pt-rise pt-rise-3 flex flex-col gap-4 px-8 pb-7 pt-6">
              <h2 className="type-body font-semibold text-fg-primary">How these numbers are made</h2>
              <dl className="tnum flex flex-col gap-3">
                {sums(r, d).map(([k, sum, note]) => (
                  <div key={k} className="flex items-baseline gap-6">
                    <dt className="w-12 shrink-0 type-body font-semibold text-fg-primary">{k}</dt>
                    <dd className="type-body font-medium text-fg-primary">{sum}</dd>
                    {note && <dd className="type-body-sm text-fg-muted">{note}</dd>}
                  </div>
                ))}
              </dl>
              <p className="type-body-sm text-fg-muted">
                Spread {fmt(d.sd_within)}
                {u} within groups of 25 parts; {fmt(d.sd_overall)}
                {u} over all parts. Formulas from the AIAG SPC manual.
              </p>
            </section>
          </>
        )}
        {!numbered && <p className="type-body text-fg-secondary">{measurement(r.parameter)} gets a number once it has enough parts and a limit.</p>}
      </div>
    </PageTransition>
  );
}

const fmt = (v: number | null) => (v === null ? "unknown" : String(Number(v.toPrecision(3))));
const lim = (v: number) => String(Number(v.toPrecision(6)));

function binWidth(d: CapabilityDetail): string {
  const b = d.bins[0];
  return b ? String(Number((b.end - b.start).toPrecision(3))) : "";
}

function weekWords(d: CapabilityDetail): string {
  const pts = d.trend.filter((p) => p.cpk !== null);
  if (pts.length < 2) return "One week so far: a trend needs at least two.";
  const below = pts.filter((p) => p.cpk! < 1.33).length;
  if (below === pts.length) return "It has been below 1.33 every week.";
  if (below === 0) return "It has been at 1.33 or more every week.";
  return `Below 1.33 in ${below} of ${pts.length} weeks.`;
}

function sums(r: CapabilityRow, d: CapabilityDetail): [string, string, string][] {
  const out: [string, string, string][] = [];
  const m = r.mean === null ? "" : String(Number(r.mean.toFixed(1)));
  const side = r.near === "upper" && r.high !== null ? { lim: r.high, eq: (sd: string) => `(${lim(r.high!)} − ${m}) ÷ (3 × ${sd})` } : r.low !== null ? { lim: r.low, eq: (sd: string) => `(${m} − ${lim(r.low!)}) ÷ (3 × ${sd})` } : null;
  const w = fmt(d.sd_within);
  const o = fmt(d.sd_overall);
  if (r.cp !== null && r.low !== null && r.high !== null) out.push(["Cp", `(${lim(r.high)} − ${lim(r.low)}) ÷ (6 × ${w}) = ${two(r.cp)}`, "the limits' width against the spread"]);
  if (r.cpk !== null && side) out.push(["Cpk", `${side.eq(w)} = ${two(r.cpk)}`, `the nearest limit, the ${r.near ?? "only"} one`]);
  if (r.pp !== null && r.low !== null && r.high !== null) out.push(["Pp", `(${lim(r.high)} − ${lim(r.low)}) ÷ (6 × ${o}) = ${two(r.pp)}`, "the same with all parts' spread"]);
  if (r.ppk !== null && side) out.push(["Ppk", `${side.eq(o)} = ${two(r.ppk)}`, ""]);
  return out;
}
