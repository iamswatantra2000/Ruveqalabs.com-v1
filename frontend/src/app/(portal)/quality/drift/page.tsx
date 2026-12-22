import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { Spark } from "@/features/drift/chart";
import { Emails } from "@/features/drift/emails";
import { Watch } from "@/features/drift/watch";
import { count, nameOf, short, value, withUnit } from "@/features/drift/words";
import { btn, Crumbs, Note, Spin, Tag } from "@/features/ncr/flow-ui";
import { Loader } from "@/features/portal/loader";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { DriftList, DriftPlant, DriftWarning, Me } from "@/lib/api/types";
import { day, dayTime } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Drift warnings" };

/** Drift warnings (docs/plans/spc-drift.md): what moves away from normal now. */
export default async function Page() {
  const [me, d] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<DriftList>("/drift")]);
  if (!me.plants.some((p) => p.permissions.act_on_spc)) notFound();
  const plants = new Map(d.plants.map((p) => [p.plant_id, p]));
  const many = plants.size > 1;
  const checking = d.plants.some((p) => p.checking);
  const failed = d.plants.some((p) => p.failed);
  const emailed = me.plants.some((p) => p.roles.includes("quality_engineer"));
  const watched = d.plants.reduce((n, p) => n + p.watched - p.learning, 0);
  const canImport = me.plants.some((p) => p.permissions.import_data === "do");
  const first = checking && !watched && !d.open.length;
  const early = !first && !watched && !d.open.length && !failed;
  const n = d.open.length;
  const now = d.open.filter((w) => !w.ended_at).length;
  const over = n - now;
  const title = first ? "Drift warnings" : early ? "Too early to tell" : now ? `${now} measurement${now === 1 ? " is" : "s are"} drifting` : n ? "Nothing is drifting now" : failed ? "The newest data isn't checked yet" : "Nothing is drifting";

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        {checking && <Watch />}
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Drift warnings" }]} />
          <div className="flex items-center justify-between gap-8">
            <h1 className="fl-h1 text-fg-primary">{title}</h1>
            {emailed && !first && !early && <Emails initial={d.emails_on} />}
          </div>
          {over > 0 && (
            <p className="type-body text-fg-secondary">
              {over} earlier drift{over === 1 ? " is" : "s are"} over, but nobody has checked {over === 1 ? "it" : "them"} yet.
            </p>
          )}
          {early && <p className="max-w-2xl type-body text-fg-secondary">Ruveqalabs needs about 1,000 parts of one part number to learn what is normal.</p>}
        </header>
        {first && <Loader size="page" text="Checking your measurements" />}
        {early && canImport && (
          <div>
            <Link href="/imports" className={btn.primary}>
              Load plant data
            </Link>
          </div>
        )}
        {failed && (
          <Note tone="warning" title="The newest data couldn't be checked">
            Ruveqalabs tries again by itself in a few minutes.
          </Note>
        )}
        {n > 0 && (
          <ul className="qi-card fl-list pt-rise pt-rise-2">
            {d.open.map((w) => (
              <li key={w.id}>
                <Row w={w} plant={plants.get(w.plant_id)!} many={many} />
              </li>
            ))}
          </ul>
        )}
        {!first && !early && (
          <p className="flex items-center gap-2 type-body-sm text-fg-muted">
            {checking ? (
              <>
                <Spin /> Checking the newest data
              </>
            ) : (
              <span>{[`${count(watched)} measurement${watched === 1 ? "" : "s"} watched.`, ...d.plants.filter((p) => p.newest_at).map((p) => `${many ? `${p.name}: data` : "Data"} up to ${dayTime(p.newest_at!, p.time_zone)}.`)].join(" ")}</span>
            )}
          </p>
        )}
        {d.checked.length > 0 && (
          <section className="pt-rise pt-rise-3 flex flex-col gap-3">
            <h2 className="fl-h3 text-fg-primary">Checked</h2>
            <ul className="qi-card fl-list">
              {d.checked.map((w) => (
                <li key={w.id}>
                  <Link href={`/quality/drift/${w.id}`} transitionTypes={["nav-forward"]} className="flex min-h-[76px] items-center justify-between gap-8 px-8 py-4 duration-fast hover:bg-sunken">
                    <span className="flex min-w-0 flex-col gap-1">
                      <span className="type-body-sm font-medium text-fg-primary">{nameOf(w)}</span>
                      <span className="truncate type-body-sm text-fg-secondary">{w.reason}</span>
                    </span>
                    <span className="shrink-0 type-body-sm text-fg-secondary">{[w.checked_by, w.checked_at && day(w.checked_at, plants.get(w.plant_id)!.time_zone)].filter(Boolean).join(", ")}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </PageTransition>
  );
}

function Row({ w, plant, many }: { w: DriftWarning; plant: DriftPlant; many: boolean }) {
  const limits = w.low !== null || w.high !== null;
  return (
    <Link href={`/quality/drift/${w.id}`} transitionTypes={["nav-forward"]} className="tnum flex items-center gap-8 px-8 py-6 duration-fast hover:bg-sunken">
      <span className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{nameOf(w)}</span>
        <span className="type-body-sm text-fg-secondary">{[short(w, dayTime(w.started_at, plant.time_zone)), w.ended_at && "over now", many && plant.name].filter(Boolean).join(" · ")}</span>
      </span>
      <Spark w={w} />
      <span className="flex w-36 shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{withUnit(w, value(w, w.now))}</span>
        <span className="type-body-sm text-fg-secondary">Normal {withUnit(w, value(w, w.normal))}</span>
      </span>
      <span className="flex w-44 shrink-0 justify-end">
        {limits && (
          <Tag tone={w.outside ? "danger" : "neutral"} dot={w.outside > 0}>
            {w.outside ? `${count(w.outside)} part${w.outside === 1 ? "" : "s"} outside` : "Within the limits"}
          </Tag>
        )}
      </span>
      <ChevronRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-fg-muted" />
    </Link>
  );
}
