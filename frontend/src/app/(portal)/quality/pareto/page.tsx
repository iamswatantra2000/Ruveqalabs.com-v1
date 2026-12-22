import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { btn, Calm, Crumbs, Tag } from "@/features/ncr/flow-ui";
import { count, defectName, PERIODS, pct, plural, query, rate, risingLine, slug, weeksFrom, whereFrom, whereWords, wk, type Place } from "@/features/pareto/words";
import { WherePicker } from "@/features/pareto/where-picker";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { Me, ParetoBar, ParetoList } from "@/lib/api/types";

export const metadata: Metadata = { title: "Defect Pareto" };

type Props = { searchParams: Promise<Record<string, string | undefined>> };

/** Defect Pareto (docs/plans/defect-pareto.md, Figma 65:1108, 66:1179): one row per defect, the
 *  most rejected parts first, the running share, and a mark on what is rising this week. */
export default async function Page({ searchParams }: Props) {
  const sp = await searchParams;
  const place: Place = { weeks: weeksFrom(sp.weeks), where: whereFrom(sp) };
  const [me, d] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<ParetoList>(`/pareto${query(place)}`)]);
  if (!me.plants.some((p) => p.permissions.investigate_8d)) notFound();
  const none = d.bars.length === 0 && !place.weeks && !place.where;
  const worst = d.bars[0]?.parts ?? 1;
  const line = risingLine(d);

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Defect Pareto" }]} />
          <div className="flex items-start justify-between gap-8">
            <div className="flex min-w-0 flex-col gap-2">
              <h1 className="fl-h1 text-fg-primary">{none ? "Defect Pareto" : d.says.replace(/\.$/, "")}</h1>
              {line && <p className="type-body text-fg-secondary">{line}</p>}
            </div>
            {!none && (
              <div className="flex shrink-0 items-center gap-4">
                <WherePicker where={place.where} weeks={place.weeks} choices={d.choices} />
                <nav aria-label="Period" className="flex gap-0.5 rounded-[10px] bg-sunken p-[3px]">
                  {PERIODS.map((p) => {
                    const on = p.weeks === place.weeks;
                    return (
                      <Link
                        key={p.label}
                        href={`/quality/pareto${query({ ...place, weeks: p.weeks })}`}
                        aria-current={on ? "page" : undefined}
                        className={`flex h-[42px] items-center rounded-[8px] px-3.5 type-body-sm duration-fast ${on ? "border border-subtle bg-surface font-medium text-fg-primary" : "text-fg-secondary hover:text-fg-primary"}`}
                      >
                        {p.label}
                      </Link>
                    );
                  })}
                </nav>
                <a href={`/api/pareto/download.csv${query(place)}`} download className={btn.ghost}>
                  Download
                </a>
              </div>
            )}
          </div>
        </header>
        {none ? (
          <Calm
            title="No inspection results yet"
            action={
              <Link href="/imports" className={btn.ghost}>
                Load a plant file
              </Link>
            }
          >
            The Pareto counts rejected parts from the inspection columns of a plant file: the result and the defect code. The files loaded so far have none.
          </Calm>
        ) : d.bars.length === 0 ? (
          <Calm title="No rejected parts here">
            {whereWords(place.where)} had no rejected parts in this period. Choose another place or a longer period.
          </Calm>
        ) : (
          <ul className="qi-card fl-list pt-rise pt-rise-2">
            {d.bars.map((b) => (
              <li key={b.code ?? "none"}>
                <Row b={b} worst={worst} place={place} />
              </li>
            ))}
          </ul>
        )}
        {!none && (
          <p className="type-body-sm text-fg-muted">
            Each rejected part counts once. Rising: the newest week&apos;s rate is at least twice the weeks before, and 5 parts more.
            {d.first_week && d.last_week ? ` Plant data ${wk(d.first_week)} to ${wk(d.last_week)}.` : ""}
          </p>
        )}
      </div>
    </PageTransition>
  );
}

function Row({ b, worst, place }: { b: ParetoBar; worst: number; place: Place }) {
  return (
    <Link href={`/quality/pareto/${slug(b)}${query(place)}`} transitionTypes={["nav-forward"]} className="tnum flex items-center gap-8 px-8 py-5 duration-fast hover:bg-sunken">
      <span className="flex w-[280px] shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{defectName(b)}</span>
        <span className="type-body-sm text-fg-secondary">
          {count(b.parts)} {plural(b.parts, "part")}
          {b.rate !== null ? ` · ${rate(b.rate)} per 1,000 checked` : ""}
        </span>
      </span>
      <span className="flex min-w-0 flex-1 items-center gap-3">
        <span aria-hidden className="h-2 flex-1 overflow-hidden rounded-full bg-sunken">
          <span className="block h-full rounded-full bg-accent-bg" style={{ width: `${Math.max(2, (100 * b.parts) / worst)}%` }} />
        </span>
        <span className="w-10 shrink-0 text-right type-body-sm font-semibold text-fg-primary">{pct(b.share)}</span>
      </span>
      <span className="flex w-[110px] shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{pct(b.running)}</span>
        <span className="type-body-sm text-fg-muted">running share</span>
      </span>
      <span className="flex w-[80px] shrink-0">
        {b.rising && (
          <Tag tone="warning" dot>
            Rising
          </Tag>
        )}
      </span>
      <ChevronRight aria-hidden size={18} strokeWidth={2} className="shrink-0 text-fg-muted" />
    </Link>
  );
}
