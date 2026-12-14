"use client";

import { BookOpen, ClipboardList, DatabaseZap, History, House, LayoutGrid, Sparkles, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

export type RailData = {
  /** Open NCRs, shown as a count next to "NCRs". */
  openNcrs: number | null;
  /** MES data freshness per plant, from /imports/health. */
  mes: { plant: string; lastAt: string | null }[];
};

type NavItem = { href: string; label: string; Icon: LucideIcon; count?: number | null };

const DAY = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: "Asia/Kolkata" });

/** Left rail v2 (Figma 21:1357), 232 px: airy nav, then MES-data freshness. */
export function LeftRail({ data }: { data: RailData }) {
  const pathname = usePathname();
  const nav: NavItem[] = [
    // Back to the Quality Intelligence hub (dashboard → Quality → this tool).
    { href: "/quality", label: "Quality tools", Icon: LayoutGrid },
    { href: "/home", label: "Home", Icon: House },
    { href: "/ncrs", label: "NCRs", Icon: ClipboardList, count: data.openNcrs },
  ];
  const latest = data.mes.map((m) => m.lastAt).filter(Boolean).sort().at(-1) ?? null;
  return (
    <nav
      aria-label="Main"
      className="app-glass-soft sticky top-[var(--app-topbar-h)] flex h-[calc(100dvh-var(--app-topbar-h))] w-[var(--rail-w)] shrink-0 flex-col justify-between border-r border-subtle px-3.5 py-6"
    >
      <div className="flex flex-col gap-5">
        <ul className="flex flex-col gap-1">
          {nav.map((item) => (
            <RailLink key={item.href} item={item} active={pathname === item.href || pathname.startsWith(`${item.href}/`)} />
          ))}
          <li>
            <span
              aria-disabled="true"
              title="Ask the MES arrives with its slice"
              className="flex h-[38px] cursor-default items-center gap-3 rounded-[8px] px-[9px] type-body text-fg-muted"
            >
              <Sparkles aria-hidden size={18} strokeWidth={1.75} className="text-ai-fg" />
              Ask the MES
              <span className="ml-auto rounded-full border border-ai-border bg-ai-bg px-1.5 type-caption text-ai-fg">Soon</span>
            </span>
          </li>
        </ul>
        <span aria-hidden className="mx-[9px] h-px bg-subtle" />
        <ul className="flex flex-col gap-1">
          <RailLink item={{ href: "/docs", label: "Docs", Icon: BookOpen }} active={false} />
        </ul>
      </div>
      <div className="flex flex-col gap-2 rounded-card border border-subtle bg-surface/70 p-3.5">
        <p className="flex items-center gap-2 type-caption text-fg-primary">
          <DatabaseZap aria-hidden size={14} strokeWidth={1.75} className="text-fg-muted" />
          {latest ? `MES data to ${DAY.format(new Date(latest))}` : "No MES data yet"}
        </p>
        {data.mes.length > 0 ? (
          <ul className="flex flex-col gap-1">
            {data.mes.map((m) => (
              <li key={m.plant} className="flex items-center gap-2 type-caption text-fg-muted">
                <span aria-hidden className={`size-1.5 rounded-full ${fresh(m.lastAt) ? "bg-success-solid" : "bg-warning-solid"}`} />
                {m.plant} · {m.lastAt ? ago(m.lastAt) : "none"}
              </li>
            ))}
          </ul>
        ) : (
          <Link href="/imports" className="type-caption text-accent-fg hover:underline">
            Import a week of data
          </Link>
        )}
        <p className="flex items-center gap-1.5 border-t border-subtle pt-2 type-caption text-fg-muted">
          <History aria-hidden size={12} strokeWidth={1.75} />
          Audit trail on
        </p>
      </div>
    </nav>
  );
}

function RailLink({ item: { href, label, Icon, count }, active }: { item: NavItem; active: boolean }) {
  return (
    <li>
      <Link
        href={href}
        // Up to the hub slides back; moves inside the app need no slide.
        transitionTypes={href === "/quality" ? ["nav-back"] : undefined}
        aria-current={active ? "page" : undefined}
        className="flex h-[38px] items-center gap-3 rounded-[8px] px-[9px] type-body text-fg-secondary duration-fast hover:bg-surface hover:text-fg-primary aria-[current=page]:bg-surface aria-[current=page]:font-semibold aria-[current=page]:text-fg-primary aria-[current=page]:shadow-[0_1px_2px_var(--border-default)]"
      >
        <Icon aria-hidden size={18} strokeWidth={1.75} className={active ? "text-accent-fg" : ""} />
        {label}
        {count != null && count > 0 && <span className="ml-auto type-caption text-fg-muted tnum">{count}</span>}
      </Link>
    </li>
  );
}

const DAY_MS = 86_400_000;
function fresh(iso: string | null): boolean {
  return Boolean(iso) && Date.now() - new Date(iso as string).getTime() < 2 * DAY_MS;
}
function ago(iso: string): string {
  const days = Math.floor((Date.now() - new Date(iso).getTime()) / DAY_MS);
  return days <= 0 ? "fresh" : days === 1 ? "1 day old" : `${days} days old`;
}
