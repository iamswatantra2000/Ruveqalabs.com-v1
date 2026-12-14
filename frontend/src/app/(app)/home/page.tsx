import { ArrowRight, CheckCircle2, ClipboardList, DatabaseZap, Hourglass } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { Button, ButtonLink } from "@/components/ui/button";
import { ago, byUrgency, metaLine, needsMe, nextAction, urgencyOf, whoFrom, type Who } from "@/features/ncr/queue";
import { STAGES, StageTrack, stageOf, type Stage } from "@/features/ncr/stage";
import { StatusChip } from "@/features/ncr/status-chip";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, Me, Ncr, NcrList } from "@/lib/api/types";

export const metadata: Metadata = { title: "Home" };

const TZ = "Asia/Kolkata";
const TODAY = new Intl.DateTimeFormat("en-IN", { weekday: "long", day: "numeric", month: "short", timeZone: TZ });
const HOUR = new Intl.DateTimeFormat("en-IN", { hour: "numeric", hour12: false, timeZone: TZ });
const DAY = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: TZ });

function greeting(now: Date): string {
  const h = Number(HOUR.format(now));
  return h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

/** Home v2 (Figma 24:1557): greeting, stage strip, "Up next" hero and the queue, from the real
 *  NCR list. The copilot card waits for the investigation slice. */
export default async function Page() {
  const [me, list, health] = await Promise.all([
    apiGet<Me>("/auth/me"),
    apiGet<NcrList>("/ncrs"),
    apiGet<DataHealth>("/imports/health").catch(() => null),
  ]);
  const now = new Date();
  const canRaise = me.plants.some((p) => p.permissions.raise_ncr === "do");
  const who = whoFrom(me);
  const mine = list.items.filter((n) => needsMe(n, who)).sort(byUrgency);
  const waiting = list.items.filter((n) => n.status === "in_review" && !needsMe(n, who));
  const [upNext, ...rest] = mine;
  const plants = me.plants.map((p) => p.name).join(", ");

  const count = (stage: Stage) => list.items.filter((n) => stageOf(n.status) === stage).length;
  const drafts = list.items.filter((n) => n.status === "draft").length;
  const uncontained = list.items.filter((n) => n.status === "investigating").length;
  const strip: { stage: Stage; note: string; tone?: "danger" | "warning" }[] = [
    {
      stage: "Contain",
      note: uncontained ? `${uncontained} not contained yet` : drafts ? `${drafts} draft${drafts === 1 ? "" : "s"} to raise` : "nothing open",
      tone: uncontained ? "danger" : drafts ? "warning" : undefined,
    },
    { stage: "Find cause", note: "contained, cause next" },
    { stage: "Write 8D", note: "drafted with the copilot" },
    { stage: "Approve", note: "with the approver" },
    { stage: "Act and close", note: "actions to verify" },
    { stage: "Closed", note: "all time" },
  ];

  return (
    <PageTransition>
    <div className="mx-auto flex max-w-[1160px] flex-col gap-9">
      <header className="flex flex-wrap items-end justify-between gap-6">
        <div className="flex flex-col gap-2">
          <p className="type-body-sm text-fg-muted">
            {TODAY.format(now)} · {plants}
          </p>
          <h1 className="font-display text-[28px] leading-9 font-semibold tracking-[-0.02em] text-fg-primary">
            {greeting(now)}.{" "}
            <span className="text-fg-secondary">
              {mine.length === 0 ? "You are all caught up." : `${mine.length} thing${mine.length === 1 ? "" : "s"} need${mine.length === 1 ? "s" : ""} you today.`}
            </span>
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="ai" aria-disabled="true" title="Ask the MES arrives with its slice">
            Ask the MES
          </Button>
          {canRaise && <ButtonLink href="/ncrs/new">New NCR</ButtonLink>}
        </div>
      </header>

      <section aria-label="NCRs by stage" className="app-card grid grid-cols-2 overflow-hidden md:grid-cols-3 xl:grid-cols-6">
        {strip.map(({ stage, note, tone }, i) => (
          <Link
            key={stage}
            href={`/ncrs?tab=${stage === "Closed" ? "closed" : "open"}`}
            className={`flex flex-col gap-1.5 px-5 py-4 duration-fast hover:bg-sunken ${i > 0 ? "xl:border-l xl:border-subtle" : ""}`}
          >
            <span className="flex items-center gap-2 type-caption text-fg-muted">
              {stage !== "Closed" && <span className="tnum">{STAGES.indexOf(stage) + 1}</span>}
              {stage}
            </span>
            <span className="font-display text-[26px] leading-8 font-semibold text-fg-primary tnum">{count(stage)}</span>
            <span className={`type-caption ${tone === "danger" ? "text-danger-fg" : tone === "warning" ? "text-warning-fg" : "text-fg-muted"}`}>{note}</span>
          </Link>
        ))}
      </section>

      <div className="grid gap-8 xl:grid-cols-[minmax(0,1fr)_340px]">
        <div className="flex flex-col gap-5">
          {upNext ? (
            <>
              <UpNext ncr={upNext} who={who} />
              {rest.length > 0 && (
                <section className="flex flex-col gap-3">
                  <h2 className="type-label text-fg-muted">Then</h2>
                  <ul className="app-card divide-y divide-subtle">
                    {rest.slice(0, 4).map((n) => (
                      <QueueRow key={n.id} ncr={n} who={who} />
                    ))}
                  </ul>
                  {rest.length > 4 && (
                    <Link href="/ncrs" className="self-start type-body-sm font-medium text-accent-fg hover:underline">
                      See all {mine.length} in the NCR list
                    </Link>
                  )}
                </section>
              )}
            </>
          ) : (
            <section className="app-card flex flex-col items-center gap-3 px-8 py-16 text-center">
              <span className="flex size-11 items-center justify-center rounded-full bg-success-bg text-success-fg">
                <CheckCircle2 aria-hidden size={22} strokeWidth={1.75} />
              </span>
              <h2 className="type-title-2 text-fg-primary">You are all caught up</h2>
              <p className="max-w-sm type-body-sm text-fg-secondary">
                Nothing needs your move right now. New complaints and returned 8Ds will land here first.
              </p>
              <div className="mt-2 flex gap-2">
                <ButtonLink variant="secondary" href="/ncrs?tab=waiting">
                  See waiting on others
                </ButtonLink>
                {canRaise && (
                  <ButtonLink variant="ghost" href="/ncrs/new">
                    New NCR
                  </ButtonLink>
                )}
              </div>
            </section>
          )}
        </div>

        <aside className="flex flex-col gap-5">
          <section className="app-card flex flex-col gap-3 p-5">
            <h2 className="flex items-center gap-2 type-title-3 text-fg-primary">
              <Hourglass aria-hidden size={16} strokeWidth={1.75} className="text-fg-muted" />
              Waiting on others
            </h2>
            {waiting.length ? (
              <ul className="flex flex-col gap-2.5">
                {waiting.slice(0, 4).map((n) => (
                  <li key={n.id}>
                    <Link href={`/ncrs/${n.id}`} className="flex flex-col gap-0.5 rounded-[8px] duration-fast hover:text-accent-fg">
                      <span className="type-body-sm font-medium">{n.title}</span>
                      <span className="type-caption text-fg-muted">
                        <span className="font-mono">{n.number}</span> · with the approver
                      </span>
                    </Link>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="type-body-sm text-fg-muted">Nothing is with anyone else.</p>
            )}
          </section>

          <section className="app-card flex flex-col gap-3 p-5">
            <h2 className="flex items-center gap-2 type-title-3 text-fg-primary">
              <DatabaseZap aria-hidden size={16} strokeWidth={1.75} className="text-fg-muted" />
              MES data
            </h2>
            {health && health.plants.length > 0 ? (
              <ul className="flex flex-col gap-2">
                {health.plants.map((p) => {
                  const stale = !p.last_at || now.getTime() - new Date(p.last_at).getTime() > 2 * 86_400_000;
                  return (
                    <li key={p.plant_id} className="flex items-center justify-between gap-3 type-body-sm">
                      <span className="text-fg-secondary">
                        {p.plant_name}
                        {p.last_at && <span className="text-fg-muted"> · to {DAY.format(new Date(p.last_at))}</span>}
                      </span>
                      <span
                        className={`rounded-full border px-2 type-caption ${
                          !p.last_at
                            ? "border-danger-border bg-danger-bg text-danger-fg"
                            : stale
                              ? "border-warning-border bg-warning-bg text-warning-fg"
                              : "border-success-border bg-success-bg text-success-fg"
                        }`}
                      >
                        {!p.last_at ? "Missing" : stale ? "Stale" : "Fresh"}
                      </span>
                    </li>
                  );
                })}
              </ul>
            ) : (
              <p className="type-body-sm text-fg-muted">No MES data imported yet.</p>
            )}
            <ButtonLink variant="secondary" size="sm" href="/imports" className="self-start">
              Import data
            </ButtonLink>
          </section>
        </aside>
      </div>
    </div>
    </PageTransition>
  );
}

function UpNext({ ncr, who }: { ncr: Ncr; who: Who }) {
  const urgency = urgencyOf(ncr);
  return (
    <section aria-labelledby="up-next" className="app-card relative flex flex-col gap-4 overflow-hidden border-accent-bg/40 p-6">
      <span aria-hidden className="absolute inset-y-0 left-0 w-[3px] bg-accent-bg" />
      <div className="flex flex-wrap items-center gap-2.5">
        <p id="up-next" className="type-label text-accent-fg">
          Up next
        </p>
        {urgency === "danger" && (
          <span className="rounded-full border border-danger-border bg-danger-bg px-2 type-caption text-danger-fg">Suspect parts not contained</span>
        )}
        <StatusChip status={ncr.status} />
      </div>
      <div className="flex flex-col gap-1.5">
        <h2 className="font-display text-[22px] leading-7 font-semibold tracking-[-0.01em] text-fg-primary">
          {nextAction(ncr, who)}: {ncr.title}
        </h2>
        <p className="type-body-sm text-fg-secondary">
          <span className="font-mono text-fg-primary">{ncr.number}</span>
          {metaLine(ncr) && ` · ${metaLine(ncr)}`}
          {ncr.returned > 0 && ` · ${ncr.returned} affected`}
        </p>
      </div>
      <div className="flex items-center gap-3 type-caption text-fg-muted">
        <StageTrack stage={stageOf(ncr.status)} />
        {stageOf(ncr.status)} · raised {ago(ncr.created_at)}
      </div>
      <div className="flex items-center gap-2 pt-1">
        <ButtonLink href={`/ncrs/${ncr.id}`} icon={<ArrowRight aria-hidden size={16} strokeWidth={2} />}>
          {nextAction(ncr, who)}
        </ButtonLink>
        <ButtonLink variant="ghost" href={`/ncrs?peek=${ncr.id}`}>
          Peek
        </ButtonLink>
      </div>
    </section>
  );
}

function QueueRow({ ncr, who }: { ncr: Ncr; who: Who }) {
  const urgency = urgencyOf(ncr);
  return (
    <li className="relative flex items-center gap-4 px-5 py-3.5">
      {urgency !== "none" && (
        <span aria-hidden className={`absolute top-1/2 left-0 h-8 w-[3px] -translate-y-1/2 rounded-r ${urgency === "danger" ? "bg-danger-solid" : "bg-warning-solid"}`} />
      )}
      <span className="flex size-8 shrink-0 items-center justify-center rounded-[8px] bg-sunken text-fg-muted">
        <ClipboardList aria-hidden size={16} strokeWidth={1.75} />
      </span>
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <span className="truncate type-body font-medium text-fg-primary">{ncr.title}</span>
        <span className="truncate font-mono text-[11px] leading-4 text-fg-muted">
          {ncr.number} · {nextAction(ncr, who)} · {ago(ncr.created_at)}
        </span>
      </div>
      <StageTrack stage={stageOf(ncr.status)} className="hidden md:inline-flex" />
      <ButtonLink variant="secondary" size="sm" href={`/ncrs/${ncr.id}`}>
        Open
      </ButtonLink>
    </li>
  );
}
