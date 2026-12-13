import { ArrowRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { openTools, SECTIONS } from "@/features/portal/catalog";
import { SectionIcon } from "@/features/portal/tool-icon";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Products" };

const HOUR = new Intl.DateTimeFormat("en-IN", { hour: "numeric", hour12: false, timeZone: "Asia/Kolkata" });

function greeting(now: Date): string {
  const h = Number(HOUR.format(now));
  return h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

/** The product dashboard: where every sign-in lands. One tile per product section; only Quality
 *  Intelligence is live, so the screen holds a single, obvious choice. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const first = me.user.display_name.trim().split(/\s+/)[0];
  return (
    <div className="flex flex-col gap-12">
      <header className="pt-rise flex flex-col gap-3">
        <p className="pt-eyebrow text-accent-fg">{me.plants.map((p) => p.name).join(" · ")}</p>
        <h1 className="pt-h1 text-fg-primary">
          {greeting(new Date())}, {first}.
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
                <Link href={s.href} className="pt-glass pt-tile group min-h-[248px] gap-8 p-8">
                  <span className="pt-icon size-14">
                    <SectionIcon id={s.id} />
                  </span>
                  <span className="flex flex-col gap-2">
                    <span className="pt-h2 text-fg-primary">{s.title}</span>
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
    </div>
  );
}
