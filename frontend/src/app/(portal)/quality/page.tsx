import { ArrowRight, Lock } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { Crumbs } from "@/features/ncr/flow-ui";
import { ago, needsMe, whoFrom } from "@/features/ncr/queue";
import { freshnessOf } from "@/features/portal/briefing";
import { openTools, QUALITY, toolState, type ToolId } from "@/features/portal/catalog";
import { noAccess } from "@/features/portal/no-access";
import { PageTransition, Shared } from "@/features/portal/page-transition";
import { ToolIcon } from "@/features/portal/tool-icon";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, Me, NcrList } from "@/lib/api/types";

export const metadata: Metadata = { title: QUALITY.title };

/** Quality Intelligence: one choice between its built tools, each with one live line. The work
 *  itself (what needs you, stages, data status) is on the tool's own first screen. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  if (!openTools(QUALITY, me).length) redirect(noAccess("/quality"));
  const [list, health, drift] = await Promise.all([
    apiGet<NcrList>("/ncrs").catch(() => null),
    apiGet<DataHealth>("/imports/health").catch(() => null),
    apiGet<{ open: number }>("/drift/count").catch(() => null),
  ]);
  const tools = QUALITY.tools.filter((t) => toolState(t, me) !== "soon");
  const status: Partial<Record<ToolId, string | null>> = {
    "ncr-8d": ncrStatus(list, me),
    "trace-qa": dataStatus(health),
    "spc-drift": drift && (drift.open ? `${drift.open} to look at` : "No warnings"),
  };
  const firstOpen = tools.find((t) => toolState(t, me) === "open")?.id;

  return (
    <PageTransition>
      <div className="flex flex-col gap-12">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Products", href: "/dashboard" }, { label: QUALITY.title }]} />
          <Shared name="section-quality">
            <h1 className="pt-h1 self-start text-fg-primary">{QUALITY.title}</h1>
          </Shared>
          <p className="type-body text-fg-secondary">What do you want to do?</p>
        </header>

        <ul className="pt-rise pt-rise-2 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {tools.map((t) => {
            const open = toolState(t, me) === "open";
            const inner = (
              <>
                <span className={`pt-icon size-14 ${open ? "" : "pt-icon-muted"}`}>
                  <ToolIcon id={t.id} size={26} />
                </span>
                <span className="flex flex-col gap-2">
                  <span className={`pt-h2 ${open ? "text-fg-primary" : "text-fg-secondary"}`}>{t.title}</span>
                  <span className="type-body text-fg-secondary">{t.body}</span>
                </span>
                <span className="mt-auto flex min-h-12 items-center justify-between gap-4">
                  <span className="type-body-sm text-fg-muted">{open ? status[t.id] : "No access · ask your admin"}</span>
                  {open ? (
                    <span className={`pt-btn ${t.id === firstOpen ? "pt-btn-primary" : "pt-btn-ghost"}`}>
                      Open <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
                    </span>
                  ) : (
                    <Lock aria-hidden size={18} strokeWidth={1.75} className="text-fg-muted" />
                  )}
                </span>
              </>
            );
            const tile = "pt-glass pt-tile group h-full min-h-[288px] gap-8 p-8";
            return (
              <li key={t.id}>
                {open ? (
                  <Link href={t.href!} transitionTypes={["nav-forward"]} className={tile}>
                    {inner}
                  </Link>
                ) : (
                  <div aria-disabled="true" className={tile}>
                    {inner}
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      </div>
    </PageTransition>
  );
}

function ncrStatus(list: NcrList | null, me: Me): string | null {
  if (!list) return null;
  const who = whoFrom(me);
  const mine = list.items.filter((n) => needsMe(n, who)).length;
  if (mine) return `${mine} need${mine === 1 ? "s" : ""} you`;
  const open = list.items.filter((n) => n.status !== "closed").length;
  return open ? `${open} open, none need you` : "Nothing open";
}

function dataStatus(health: DataHealth | null): string | null {
  const fresh = freshnessOf(health, new Date());
  if (!fresh) return null;
  return fresh.at ? `Plant data added ${ago(fresh.at.toISOString())}` : "No plant data yet";
}
