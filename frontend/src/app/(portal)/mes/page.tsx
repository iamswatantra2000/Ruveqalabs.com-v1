import { ArrowRight, Lock } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { Crumbs } from "@/features/ncr/flow-ui";
import { MES, openTools, toolState } from "@/features/portal/catalog";
import { noAccess } from "@/features/portal/no-access";
import { PageTransition, Shared } from "@/features/portal/page-transition";
import { ToolIcon } from "@/features/portal/tool-icon";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

export const metadata: Metadata = { title: MES.title };

/** MES Intelligence: the apps that work beside the plant's own MES. Rlabs Studio is the first. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  if (!openTools(MES, me).length) redirect(noAccess("/mes"));
  return (
    <PageTransition>
      <div className="flex flex-col gap-12">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Products", href: "/dashboard" }, { label: MES.title }]} />
          <Shared name="section-mes">
            <h1 className="pt-h1 self-start text-fg-primary">{MES.title}</h1>
          </Shared>
          <p className="type-body text-fg-secondary">What do you want to do?</p>
        </header>
        <ul className="pt-rise pt-rise-2 grid gap-6 md:grid-cols-2">
          {MES.tools.map((t) => {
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
                  <span className="type-body-sm text-fg-muted">{open ? "Reads only. Your MES stays as it is." : "No access · ask your admin"}</span>
                  {open ? (
                    <span className="pt-btn pt-btn-primary">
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
