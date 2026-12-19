import { ArrowRight, ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { AskShortcut } from "@/features/ask/shortcut";
import { byUrgency, needsMe, whoFrom } from "@/features/ncr/queue";
import {
  Banner,
  FreshnessCard,
  freshnessOf,
  headline,
  NeedsYou,
  PatternsSoon,
  PulseStrip,
  ToolsRow,
} from "@/features/portal/briefing";
import { openTools, QUALITY } from "@/features/portal/catalog";
import { PageTransition, Shared } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, Me, NcrList, Pulse } from "@/lib/api/types";
import { weekday } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Quality Intelligence" };

/** Quality Intelligence · Briefing (Direction A, design-squad/quality-intelligence-dashboard):
 *  one sentence on how the plant is, its four numbers, the NCRs that need this person, data
 *  freshness, then the tools. One primary action. A person without NCR access gets the tools
 *  and a note, never an error. */
export default async function Page() {
  const [me, list, pulse, health] = await Promise.all([
    apiGet<Me>("/auth/me"),
    apiGet<NcrList>("/ncrs").catch(() => null),
    apiGet<Pulse>("/ncrs/pulse").catch(() => null),
    apiGet<DataHealth>("/imports/health").catch(() => null),
  ]);
  const now = new Date();
  const tz = me.plants[0]?.time_zone ?? "UTC";
  const who = whoFrom(me);
  const mine = list
    ? list.items.filter((n) => needsMe(n, who)).sort(byUrgency)
    : [];
  const fresh = freshnessOf(health, now);
  const stale = fresh?.at && fresh.stale ? weekday(fresh.at, tz) : null;
  const [lead, rest] = headline(mine.length, pulse);
  const canOpen = list !== null;

  return (
    <PageTransition>
      <div className="flex flex-col gap-10">
        {/* Never wraps: the headline takes the room left and wraps itself; the action stays on the right. */}
        <header className="pt-rise flex items-end justify-between gap-8">
          <div className="flex min-w-0 flex-1 flex-col gap-3">
            <nav aria-label="Breadcrumb">
              <ol className="flex items-center gap-1.5 type-body-sm text-fg-muted">
                <li>
                  <Link
                    href="/dashboard"
                    transitionTypes={["nav-back"]}
                    className="-mx-1 rounded-[6px] px-1 duration-fast hover:text-fg-primary"
                  >
                    Products
                  </Link>
                </li>
                <li aria-hidden>
                  <ChevronRight size={14} strokeWidth={1.75} />
                </li>
                <li aria-current="page" className="text-fg-secondary">
                  <Shared name="section-quality">
                    <span className="inline-block">{QUALITY.title}</span>
                  </Shared>
                </li>
              </ol>
            </nav>
            <p className="pt-eyebrow text-fg-muted">
              {weekday(now, tz)} · {me.plants.map((p) => p.name).join(" · ")}
            </p>
            <h1 className="pt-h1 text-balance text-fg-primary">
              {lead} <span className="text-fg-muted">{rest}</span>
            </h1>
          </div>
          {canOpen && (
            <Link
              href="/home"
              transitionTypes={["nav-forward"]}
              className="pt-btn pt-btn-primary shrink-0 whitespace-nowrap"
            >
              Open NCRs and 8D{" "}
              <ArrowRight
                aria-hidden
                size={16}
                strokeWidth={2}
                className="pt-arrow"
              />
            </Link>
          )}
        </header>

        {!pulse && (
          <Banner tone="neutral">
            You don&apos;t have access to NCRs in your plants yet. Ask your
            admin if you need it.
          </Banner>
        )}
        {pulse && stale && (
          <Banner
            tone="warning"
            action={
              <Link
                href="/imports"
                transitionTypes={["nav-forward"]}
                className="shrink-0 font-medium underline underline-offset-2"
              >
                Import MES data
              </Link>
            }
          >
            MES data was last loaded {stale}. Traces and suspect ranges only see
            parts made before then.
          </Banner>
        )}

        {openTools(QUALITY, me).some((t) => t.id === "trace-qa") && <AskShortcut />}

        {pulse && <PulseStrip pulse={pulse} />}

        {pulse && (
          <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1.55fr)_minmax(0,1fr)]">
            <NeedsYou mine={mine} who={who} />
            <div className="flex flex-col gap-4">
              <PatternsSoon />
              <FreshnessCard f={fresh} />
            </div>
          </div>
        )}

        <div className="pt-4">
          <ToolsRow me={me} />
        </div>
      </div>
    </PageTransition>
  );
}
