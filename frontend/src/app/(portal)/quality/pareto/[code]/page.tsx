import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { btn, Crumbs, Tag } from "@/features/ncr/flow-ui";
import { WeekRates } from "@/features/pareto/charts";
import { count, defectName, gapLine, plural, query, rate, weeksFrom, whereFrom, wk, type Place } from "@/features/pareto/words";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { Me, ParetoDetail } from "@/lib/api/types";
import { day, dayTime } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Defect Pareto" };

type Props = { params: Promise<{ code: string }>; searchParams: Promise<Record<string, string | undefined>> };

/** One defect (Figma 66:1010): how many and since when, week by week, where they came from, and
 *  the parts, each opening its history in Traceability Q&A. */
export default async function Page({ params, searchParams }: Props) {
  const [{ code }, sp] = await Promise.all([params, searchParams]);
  const place: Place = { weeks: weeksFrom(sp.weeks), where: whereFrom(sp) };
  const all = sp.all === "1";
  const [me, d] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<ParetoDetail>(`/pareto/${encodeURIComponent(decodeURIComponent(code))}${withAll(query(place), all)}`)]);
  const b = d.bar;
  const tz = d.time_zone;
  const ask = new Set(me.plants.filter((p) => p.permissions.ask_mes === "do").map((p) => p.id));
  const first = d.parts[0];
  const latest = d.trend.at(-1);
  const gap = gapLine(d.trend.map((w) => w.week));

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Defect Pareto", href: `/quality/pareto${query(place)}` }, { label: defectName(b) }]} />
          <div className="flex flex-wrap items-center gap-4">
            <h1 className="fl-h1 break-words text-fg-primary">
              {defectName(b)}: {count(b.parts)} {plural(b.parts, "part")}
            </h1>
            {b.rising && (
              <Tag tone="warning" dot>
                Rising
              </Tag>
            )}
          </div>
          <p className="type-body text-fg-secondary">{sentence(d)}</p>
        </header>
        <section className="qi-card pt-rise pt-rise-2 flex flex-col gap-4 px-8 pb-7 pt-6">
          <h2 className="type-body font-semibold text-fg-primary">Week by week</h2>
          <p className="type-body-sm text-fg-muted">
            Rejected parts per 1,000 checked.
            {latest && latest.rate !== null ? ` ${wk(latest.week)}: ${rate(latest.rate)}` : ""}
            {d.judged && d.before_rate !== null ? `, against ${d.before_rate ? rate(d.before_rate) : "none"} in the weeks before.` : "."}
            {gap ? ` ${gap}` : ""}
          </p>
          <WeekRates d={d} />
        </section>
        <section className="qi-card pt-rise pt-rise-3 flex flex-col gap-4 px-8 pb-7 pt-6">
          <h2 className="type-body font-semibold text-fg-primary">Where they came from</h2>
          <div className="grid grid-cols-2 gap-10">
            <Counts title="Station" items={d.stations} total={b.parts} />
            <Counts title="Part number" items={d.part_nos} total={b.parts} />
          </div>
        </section>
        <section className="qi-card pt-rise pt-rise-3 flex flex-col gap-4 px-8 pb-7 pt-6">
          <h2 className="type-body font-semibold text-fg-primary">Rejected parts</h2>
          <p className="type-body-sm text-fg-muted">
            {first ? `First on ${dayTime(first.at, tz)}. ` : ""}
            {ask.size ? "Each part opens in Traceability Q&A, with its stations, tools and material." : ""}
          </p>
          <ul className="fl-list tnum">
            {d.parts.map((p) => {
              const inner = (
                <>
                  <span className="w-[220px] shrink-0 type-body font-semibold text-fg-primary">{p.serial_no}</span>
                  <span className="w-[140px] shrink-0 type-body-sm text-fg-secondary">{dayTime(p.at, tz)}</span>
                  <span className="min-w-0 flex-1 truncate type-body-sm text-fg-secondary">{p.remarks ?? p.station ?? ""}</span>
                  {ask.has(p.plant_id) && <ChevronRight aria-hidden size={18} strokeWidth={2} className="shrink-0 text-fg-muted" />}
                </>
              );
              return (
                <li key={`${p.plant_id} ${p.serial_no}`}>
                  {ask.has(p.plant_id) ? (
                    <Link href={`/ask?plant=${p.plant_id}&q=history&v=${encodeURIComponent(p.serial_no)}`} className="flex items-center gap-6 py-3.5 duration-fast hover:bg-sunken">
                      {inner}
                    </Link>
                  ) : (
                    <div className="flex items-center gap-6 py-3.5">{inner}</div>
                  )}
                </li>
              );
            })}
          </ul>
          {!all && d.total > d.parts.length && (
            <Link href={`/quality/pareto/${code}${withAll(query(place), true)}`} scroll={false} className={`${btn.ghost} w-fit`}>
              Show all {count(d.total)}
            </Link>
          )}
          {all && d.total > d.parts.length && (
            <p className="type-body-sm text-fg-muted">
              The first {count(d.parts.length)} of {count(d.total)}.
            </p>
          )}
        </section>
      </div>
    </PageTransition>
  );
}

const withAll = (q: string, all: boolean) => (all ? `${q}${q ? "&" : "?"}all=1` : q);

function sentence(d: ParetoDetail): string {
  const b = d.bar;
  const parts: string[] = [];
  const latest = d.trend.at(-1);
  if (b.rising && latest && d.latest_week) {
    const before = d.trend.slice(0, -1).reduce((a, w) => a + w.parts, 0);
    const n = d.trend.length - 1;
    const gap = gapLine(d.trend.map((w) => w.week)) ? " with results" : "";
    parts.push(`${count(latest.parts)} in ${wk(d.latest_week)}, against ${before ? count(before) : "none"} in the ${n} earlier ${plural(n, "week")}${gap}.`);
  } else {
    parts.push(`${Math.round(b.share)}% of all rejected parts${b.rate !== null ? `, ${rate(b.rate)} per 1,000 checked` : ""}.`);
  }
  const st = d.stations[0];
  const pn = d.part_nos[0];
  if (st && d.stations.length === 1) parts.push(`All at ${st.name}${pn && d.part_nos.length === 1 ? `, on ${pn.name}` : ""}.`);
  const first = d.parts[0];
  const last = d.parts.at(-1);
  if (first && last && d.total === d.parts.length) parts.push(`${day(first.at, d.time_zone)} to ${day(last.at, d.time_zone)}.`);
  return parts.join(" ");
}

function Counts({ title, items, total }: { title: string; items: { name: string; parts: number }[]; total: number }) {
  return (
    <div className="flex flex-col gap-3">
      <h3 className="type-body-sm text-fg-muted">{title}</h3>
      <ul className="tnum flex flex-col gap-3">
        {items.slice(0, 5).map((x) => (
          <li key={x.name} className="flex items-center gap-4">
            <span className="w-[180px] shrink-0 truncate type-body text-fg-primary">{x.name}</span>
            <span aria-hidden className="h-2 flex-1 overflow-hidden rounded-full bg-sunken">
              <span className="block h-full rounded-full bg-accent-bg" style={{ width: `${Math.max(2, (100 * x.parts) / Math.max(total, 1))}%` }} />
            </span>
            <span className="w-[80px] shrink-0 text-right type-body font-semibold text-fg-primary">
              {count(x.parts)} {plural(x.parts, "part")}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
