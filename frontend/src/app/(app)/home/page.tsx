import { ArrowRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { btn, Calm, Card, FlowHeader, Group, Tag } from "@/features/ncr/flow-ui";
import { LateItems } from "@/features/ncr/late-list";
import { ago, byUrgency, metaLine, needsMe, nextAction, urgencyOf, whoFrom, type Who } from "@/features/ncr/queue";
import { STAGES, StageTrack, stageOf, type Stage } from "@/features/ncr/stage";
import { num } from "@/features/ncr/ui";
import { FreshnessCard, freshnessOf } from "@/features/portal/briefing";
import { CountUp } from "@/features/portal/count-up";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, LateItem, Me, Ncr, NcrList } from "@/lib/api/types";
import { weekday } from "@/lib/plant-time";

export const metadata: Metadata = { title: "NCRs and 8D" };


/** 8D home (Figma 04, S1): what needs you, the five stages, the next NCR, then the queue. */
export default async function Page() {
  const [me, list, health, late] = await Promise.all([
    apiGet<Me>("/auth/me"),
    apiGet<NcrList>("/ncrs"),
    apiGet<DataHealth>("/imports/health").catch(() => null),
    apiGet<{ items: LateItem[] }>("/ncrs/late"),
  ]);
  const now = new Date();
  const canRaise = me.plants.some((p) => p.permissions.raise_ncr === "do");
  const seesData = me.plants.some((p) => p.permissions.import_data !== undefined);
  const onFloor = me.plants.some((p) => p.permissions.sign_handover === "do"); // supervisors run the floor
  const who = whoFrom(me);
  const mine = list.items.filter((n) => needsMe(n, who)).sort(byUrgency);
  const waiting = list.items.filter((n) => n.status !== "closed" && !needsMe(n, who));
  const [upNext, ...then] = mine;

  const count = (stage: Stage) => list.items.filter((n) => stageOf(n.status) === stage).length;
  const uncontained = list.items.filter((n) => n.status === "investigating").length;
  const drafts = list.items.filter((n) => n.status === "draft").length;
  const note: Record<(typeof STAGES)[number], string> = {
    Contain: uncontained ? `${uncontained} not contained` : drafts ? `${drafts} draft${drafts === 1 ? "" : "s"}` : "none waiting",
    "Find cause": "contained, cause next",
    "Write 8D": "being written",
    Approve: "with the quality head",
    "Act and close": "fixes to finish",
  };

  return (
    <PageTransition>
      <div className="flex flex-col gap-10">
        <FlowHeader
          eyebrow={`${weekday(now, me.plants[0]?.time_zone ?? "UTC")} · ${me.plants.map((p) => p.name).join(" · ")}`}
          lead={mine.length ? `${mine.length} NCR${mine.length === 1 ? " needs" : "s need"} you.` : "You're all caught up."}
          rest={mine.length ? `Start with ${upNext?.title}.` : waiting.length ? `${waiting.length} ${waiting.length === 1 ? "is" : "are"} with others.` : "Nothing is open."}
        >
          {canRaise && (
            <Link href="/ncrs/new" transitionTypes={["nav-forward"]} className={btn.primary}>
              Raise an NCR
            </Link>
          )}
        </FlowHeader>

        <section aria-label="NCRs by stage" className="qi-card qi-kpis qi-kpis-5 pt-rise pt-rise-2">
          {STAGES.map((stage) => {
            const n = count(stage);
            const danger = stage === "Contain" && uncontained > 0;
            return (
              <Link key={stage} href="/ncrs" transitionTypes={["nav-forward"]} className="qi-kpi duration-fast hover:bg-sunken">
                <span className="type-caption text-fg-muted">{stage}</span>
                <span className={`qi-value tnum ${danger ? "text-danger-fg" : "text-fg-primary"}`}>
                  <CountUp value={n} />
                </span>
                <span className={`type-caption ${danger ? "text-danger-fg" : "text-fg-muted"}`}>{n ? note[stage] : "none"}</span>
              </Link>
            );
          })}
        </section>

        <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
          <div className="pt-rise pt-rise-3 flex min-w-0 flex-col gap-6">
            <LateItems items={late.items} />
            {upNext ? (
              <>
                <UpNext ncr={upNext} who={who} />
                {then.length > 0 && (
                  <Group title="Then">
                    <ul className="qi-card">
                      {then.slice(0, 4).map((n, i) => (
                        <li key={n.id}>
                          <Link href={`/ncrs/${n.id}`} transitionTypes={["nav-forward"]} className="qi-row" style={{ "--i": i } as React.CSSProperties}>
                            <span aria-hidden className="qi-rail" data-tone={urgencyOf(n)} />
                            <span className="flex min-w-0 flex-col gap-1">
                              <span className="truncate type-body font-semibold text-fg-primary">{n.title}</span>
                              <span className="truncate type-body-sm text-fg-muted">
                                <span className="font-mono text-[12.5px]">{n.number}</span> · raised {ago(n.created_at)}
                              </span>
                            </span>
                            <span className={btn.ghostSm}>
                              {nextAction(n, who)} <ArrowRight aria-hidden size={15} strokeWidth={2} className="pt-arrow" />
                            </span>
                          </Link>
                        </li>
                      ))}
                    </ul>
                  </Group>
                )}
              </>
            ) : (
              <Calm title="Nothing needs you right now">New complaints and returned 8Ds land here first.</Calm>
            )}
            {list.items.length > 0 && (
              <Link href="/ncrs" transitionTypes={["nav-forward"]} className={`${btn.ghostSm} self-start`}>
                See all NCRs <ArrowRight aria-hidden size={15} strokeWidth={2} className="pt-arrow" />
              </Link>
            )}
          </div>

          <aside className="pt-rise pt-rise-4 flex flex-col gap-6">
            <Card title="Waiting on others">
              {waiting.length ? (
                <ul className="flex flex-col gap-4">
                  {waiting.slice(0, 4).map((n) => (
                    <li key={n.id}>
                      <Link href={`/ncrs/${n.id}`} transitionTypes={["nav-forward"]} className="flex flex-col gap-1 rounded-[8px] duration-fast hover:text-accent-fg">
                        <span className="type-body font-medium">{n.title}</span>
                        <span className="type-body-sm text-fg-muted">{stageOf(n.status)}</span>
                      </Link>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="type-body-sm text-fg-muted">Nothing is with anyone else.</p>
              )}
            </Card>
            {seesData && <FreshnessCard f={freshnessOf(health, now)} />}
            {onFloor && (
              <Card title="Sorting tasks">
                <p className="type-body-sm text-fg-secondary">Tick off the parts your shift has sorted or put on hold.</p>
                <Link href="/floor/containment" className={`${btn.ghostSm} mt-1 self-start`}>
                  Open the floor view <ArrowRight aria-hidden size={15} strokeWidth={2} className="pt-arrow" />
                </Link>
              </Card>
            )}
          </aside>
        </div>
      </div>
    </PageTransition>
  );
}

function UpNext({ ncr, who }: { ncr: Ncr; who: Who }) {
  const stage = stageOf(ncr.status);
  return (
    <section aria-labelledby="up-next" className="qi-card flex flex-col gap-6 p-8">
      <div className="flex items-center gap-3">
        <p className="type-label text-fg-muted">Up next</p>
        {urgencyOf(ncr) === "danger" && (
          <Tag tone="danger" dot>
            Not contained
          </Tag>
        )}
      </div>
      <div className="flex flex-col gap-2">
        <h2 id="up-next" className="pt-h2 text-fg-primary">
          {ncr.title}
        </h2>
        <p className="type-body text-fg-secondary">{[metaLine(ncr), ncr.returned > 0 && `${num(ncr.returned)} affected`].filter(Boolean).join(" · ")}</p>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <span className="flex flex-wrap items-center gap-3 type-body-sm text-fg-muted">
          <StageTrack stage={stage} />
          <span className="text-fg-secondary">{stage}</span>
          <span className="font-mono text-[12.5px]">{ncr.number}</span>
        </span>
        <Link href={`/ncrs/${ncr.id}`} transitionTypes={["nav-forward"]} className={btn.ghostSm}>
          {nextAction(ncr, who)} <ArrowRight aria-hidden size={15} strokeWidth={2} className="pt-arrow" />
        </Link>
      </div>
    </section>
  );
}
