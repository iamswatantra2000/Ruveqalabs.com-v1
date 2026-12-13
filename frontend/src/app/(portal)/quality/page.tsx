import { ArrowRight, ChevronRight, Lock } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { QUALITY, toolState, type Tool } from "@/features/portal/catalog";
import { ToolIcon } from "@/features/portal/tool-icon";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Quality Intelligence" };

/** Quality Intelligence hub: every quality tool, one tap from its sub-app. Built tools are large
 *  tiles; the ones not built yet sit together in one quiet "Coming next" list, so the screen
 *  stays a short choice (Hick) and nothing that can't be opened looks like it can. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const built = QUALITY.tools.filter((t) => toolState(t, me) !== "soon");
  const soon = QUALITY.tools.filter((t) => toolState(t, me) === "soon");

  return (
    <div className="flex flex-col gap-12">
      <header className="pt-rise flex flex-col gap-3">
        <nav aria-label="Breadcrumb">
          <ol className="flex items-center gap-1.5 type-body-sm text-fg-muted">
            <li>
              <Link href="/dashboard" className="rounded-[6px] px-1 -mx-1 duration-fast hover:text-fg-primary">
                Products
              </Link>
            </li>
            <li aria-hidden>
              <ChevronRight size={14} strokeWidth={1.75} />
            </li>
            <li aria-current="page" className="text-fg-secondary">
              {QUALITY.title}
            </li>
          </ol>
        </nav>
        <h1 className="pt-h1 text-fg-primary">{QUALITY.title}</h1>
        <p className="max-w-xl type-body text-fg-secondary">{QUALITY.body}</p>
      </header>

      <ul aria-label="Quality tools" className="pt-rise pt-rise-2 grid gap-6 lg:grid-cols-2">
        {built.map((t) => (
          <li key={t.id}>
            <ToolTile tool={t} open={toolState(t, me) === "open"} />
          </li>
        ))}
      </ul>

      {soon.length > 0 && (
        <section aria-labelledby="soon" className="pt-rise pt-rise-3 flex flex-col gap-4">
          <h2 id="soon" className="type-label text-fg-muted">
            Coming next
          </h2>
          <ul className="pt-glass grid divide-y divide-subtle md:grid-cols-2 md:divide-y-0">
            {soon.map((t, i) => (
              <li key={t.id} className={`flex items-center gap-4 px-6 py-5 ${i >= 2 ? "md:border-t md:border-subtle" : ""} ${i % 2 ? "md:border-l md:border-subtle" : ""}`}>
                <span className="pt-icon pt-icon-muted size-10">
                  <ToolIcon id={t.id} size={18} />
                </span>
                <span className="flex min-w-0 flex-col gap-0.5">
                  <span className="type-body font-medium text-fg-secondary">{t.title}</span>
                  <span className="type-body-sm text-fg-muted">{t.body}</span>
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

function ToolTile({ tool, open }: { tool: Tool; open: boolean }) {
  const inner = (
    <>
      <span className="flex items-start justify-between gap-4">
        <span className={`pt-icon size-12 ${open ? "" : "pt-icon-muted"}`}>
          <ToolIcon id={tool.id} />
        </span>
        {!open && (
          <span className="flex items-center gap-1.5 rounded-full border border-subtle bg-sunken px-2.5 py-1 type-caption text-fg-muted">
            <Lock aria-hidden size={12} strokeWidth={2} /> No access
          </span>
        )}
      </span>
      <span className="flex flex-col gap-2">
        <span className="pt-h2 text-fg-primary">{tool.title}</span>
        <span className="type-body text-fg-secondary">{tool.body}</span>
      </span>
      <span className="mt-auto flex items-center justify-end">
        {open ? (
          <span className="pt-btn pt-btn-primary">
            Open <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </span>
        ) : (
          <span className="type-body-sm text-fg-muted">Ask your admin if you need it.</span>
        )}
      </span>
    </>
  );
  const cls = "pt-glass pt-tile min-h-[232px] gap-6 p-7";
  return open ? (
    <Link href={tool.href!} className={cls}>
      {inner}
    </Link>
  ) : (
    <div aria-disabled="true" className={`${cls} opacity-70`}>
      {inner}
    </div>
  );
}
