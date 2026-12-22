import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { centred, chip, limitsWords, PERIODS, periodWords, query, rowName, shortSays, two, weeksFrom } from "@/features/capability/words";
import { btn, Calm, Crumbs, Tag } from "@/features/ncr/flow-ui";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { CapabilityList, CapabilityRow, Me } from "@/lib/api/types";
import { day } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Process capability" };

type Props = { searchParams: Promise<{ weeks?: string }> };

/** Process capability (docs/plans/process-capability.md, Figma 60:1093): one row per
 *  measurement and tool, worst Cpk first. Colour with words, then the number, then a sentence. */
export default async function Page({ searchParams }: Props) {
  const weeks = weeksFrom((await searchParams).weeks);
  const [me, d] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<CapabilityList>(`/capability${query(weeks)}`)]);
  if (!me.plants.some((p) => p.permissions.act_on_spc)) notFound();
  const numbered = d.rows.filter((r) => r.cpk !== null);
  const poor = numbered.filter((r) => r.level === "poor").length;
  const none = d.rows.length === 0;
  const noLimits = !none && numbered.length === 0 && d.rows.every((r) => r.why === "no_limits");
  const title = none || noLimits ? "Process capability" : poor ? `${poor} of ${numbered.length} measurement${numbered.length === 1 ? "" : "s"} not capable` : "Every measurement is capable";
  const tz = new Map(me.plants.map((p) => [p.id, p.time_zone]));
  const first = d.rows[0];
  const span: [string, string] | null = first
    ? [d.rows.reduce((a, r) => (r.first_at < a ? r.first_at : a), first.first_at), d.rows.reduce((a, r) => (r.last_at > a ? r.last_at : a), first.last_at)]
    : null;
  const zone = tz.get(first?.plant_id ?? "") ?? "UTC";

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Process capability" }]} />
          <div className="flex items-center justify-between gap-8">
            <h1 className="fl-h1 text-fg-primary">{title}</h1>
            {!(none && !weeks) && !noLimits && (
              <div className="flex shrink-0 items-center gap-4">
                <nav aria-label="Period" className="flex gap-0.5 rounded-[10px] bg-sunken p-[3px]">
                  {PERIODS.map((p) => {
                    const on = p.weeks === weeks;
                    return (
                      <Link
                        key={p.label}
                        href={`/quality/capability${query(p.weeks)}`}
                        aria-current={on ? "page" : undefined}
                        className={`flex h-[42px] items-center rounded-[8px] px-3.5 type-body-sm duration-fast ${on ? "border border-subtle bg-surface font-medium text-fg-primary" : "text-fg-secondary hover:text-fg-primary"}`}
                      >
                        {p.label}
                      </Link>
                    );
                  })}
                </nav>
                <a href={`/api/capability/download.csv${query(weeks)}`} download className={btn.ghost}>
                  Download
                </a>
              </div>
            )}
          </div>
        </header>
        {none || noLimits ? (
          <Calm
            title={none ? "No measurements in the plant data yet" : "No measurements with limits yet"}
            action={
              <Link href="/imports" className={btn.ghost}>
                {none ? "Load a plant file" : "Match your columns"}
              </Link>
            }
          >
            {none
              ? "Capability is worked out from the measured values in the plant files, such as press force or torque."
              : "Capability needs a lower or upper limit for each measurement. The plant files loaded so far have values, but no column was matched to the limits."}
          </Calm>
        ) : (
          <ul className="qi-card fl-list pt-rise pt-rise-2">
            {d.rows.map((r) => (
              <li key={r.id}>
                <Row r={r} weeks={weeks} />
              </li>
            ))}
          </ul>
        )}
        {!none && !noLimits && (
          <p className="type-body-sm text-fg-muted">
            Capable at Cpk 1.67 or more · below target from 1.33 · not capable under 1.33. Each tool has its own row.{" "}
            {span ? `Plant data ${day(span[0], zone)} to ${day(span[1], zone)}.` : `${periodWords(weeks)}.`}
          </p>
        )}
      </div>
    </PageTransition>
  );
}

function Row({ r, weeks }: { r: CapabilityRow; weeks: number | null }) {
  const c = chip(r);
  return (
    <Link href={`/quality/capability/${r.id}${query(weeks)}`} transitionTypes={["nav-forward"]} className="tnum flex items-center gap-8 px-8 py-5 duration-fast hover:bg-sunken">
      <span className="flex w-[300px] shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{rowName(r)}</span>
        <span className="type-body-sm text-fg-secondary">{limitsWords(r)}</span>
      </span>
      <span className="flex w-[130px] shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{r.cpk === null ? "No Cpk" : `Cpk ${two(r.cpk)}`}</span>
        <span className="type-body-sm text-fg-muted">{centred(r)}</span>
      </span>
      <span className="flex w-[130px] shrink-0">
        <Tag tone={c.tone} dot>
          {c.label}
        </Tag>
      </span>
      <span className="min-w-0 flex-1 type-body-sm text-fg-secondary">{shortSays(r)}</span>
      <ChevronRight aria-hidden size={18} strokeWidth={2} className="shrink-0 text-fg-muted" />
    </Link>
  );
}
