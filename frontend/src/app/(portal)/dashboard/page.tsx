import { ArrowRight, ChevronRight, Factory, UsersRound } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { peopleAccess } from "@/features/admin/people/access";
import { openTools, SECTIONS } from "@/features/portal/catalog";
import { PageTransition, Shared } from "@/features/portal/page-transition";
import { SectionIcon } from "@/features/portal/tool-icon";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";
import { time } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Products" };

const ADMIN = [
  { href: "/people", title: "People and Employee IDs", body: "Issue a sign-in ID for someone new, or replace a lost one.", icon: UsersRound },
  { href: "/plant-settings", title: "Plant settings", body: "Time zone, defect names and limits of your plant.", icon: Factory },
];

function greeting(now: Date, tz: string): string {
  const h = Number(time(now, tz).slice(0, 2));
  return h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

/** The product dashboard: where every sign-in lands. One tile per product section; only Quality
 *  Intelligence is live, so the screen holds a single, obvious choice. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const first = me.user.display_name.trim().split(/\s+/)[0];
  return (
    <PageTransition>
    <div className="flex flex-col gap-12">
      <header className="pt-rise flex flex-col gap-3">
        <p className="pt-eyebrow text-accent-fg">{me.plants.map((p) => p.name).join(" · ")}</p>
        <h1 className="pt-h1 text-fg-primary">
          {greeting(new Date(), me.plants[0]?.time_zone ?? "UTC")}, {first}.
        </h1>
        <p className="max-w-xl type-body text-fg-secondary">Choose where you want to work today.</p>
      </header>

      <section aria-labelledby="products" className="pt-rise pt-rise-2 flex flex-col gap-5">
        <h2 id="products" className="type-label text-fg-muted">
          Your products
        </h2>
        <ul className="grid gap-6 lg:grid-cols-2">
          {SECTIONS.map((s) => {
            const ready = openTools(s, me).length;
            return (
              <li key={s.id}>
                <Link href={s.href} transitionTypes={["nav-forward"]} className="pt-glass pt-tile group min-h-[248px] gap-8 p-8">
                  <span className="pt-icon size-14">
                    <SectionIcon id={s.id} />
                  </span>
                  <span className="flex flex-col gap-2">
                    <Shared name={`section-${s.id}`}>
                      <span className="pt-h2 self-start text-fg-primary">{s.title}</span>
                    </Shared>
                    <span className="type-body text-fg-secondary">{s.body}</span>
                  </span>
                  <span className="mt-auto flex items-center justify-between gap-4">
                    <span className="type-body-sm text-fg-muted">
                      {ready} tool{ready === 1 ? "" : "s"} ready · {s.tools.length - ready} coming
                    </span>
                    <span className="pt-btn pt-btn-primary">
                      Open <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
                    </span>
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      </section>

      {peopleAccess(me) && (
        <section aria-labelledby="admin" className="pt-rise pt-rise-3 flex flex-col gap-4">
          <h2 id="admin" className="type-label text-fg-muted">
            Admin
          </h2>
          {ADMIN.map(({ href, title, body, icon: Icon }) => (
            <Link key={href} href={href} transitionTypes={["nav-forward"]} className="pt-glass pt-tile group flex-row items-center gap-5 px-6 py-5">
              <span className="pt-icon size-11">
                <Icon aria-hidden size={20} strokeWidth={1.75} />
              </span>
              <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                <span className="type-body font-semibold text-fg-primary">{title}</span>
                <span className="type-body-sm text-fg-muted">{body}</span>
              </span>
              <ChevronRight aria-hidden size={18} strokeWidth={1.75} className="pt-arrow text-fg-muted" />
            </Link>
          ))}
        </section>
      )}
    </div>
    </PageTransition>
  );
}
