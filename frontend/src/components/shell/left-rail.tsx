"use client";

import { BookOpen, ClipboardList, DatabaseZap, History, House, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

type NavItem = { href: string; label: string; Icon: LucideIcon };

// Only areas that exist; the rest (Ask the MES, Reports…) join with their slices.
const NAV: NavItem[] = [
  { href: "/home", label: "Home", Icon: House },
  { href: "/ncrs", label: "NCRs & 8Ds", Icon: ClipboardList },
  { href: "/imports", label: "Imports", Icon: DatabaseZap },
  { href: "/docs", label: "Docs", Icon: BookOpen },
];

/** Left rail, 232 px: labelled navigation, then the "Audit trail on" card. */
export function LeftRail() {
  const pathname = usePathname();
  return (
    <nav
      aria-label="Main"
      className="sticky top-[var(--topbar-h)] flex h-[calc(100dvh-var(--topbar-h))] w-[var(--rail-w)] shrink-0 flex-col justify-between border-r border-subtle bg-surface p-3"
    >
      <ul className="flex flex-col gap-0.5">
        {NAV.map(({ href, label, Icon }) => {
          const active = pathname === href || pathname.startsWith(`${href}/`);
          return (
            <li key={href}>
              <Link
                href={href}
                aria-current={active ? "page" : undefined}
                className="flex h-control-md items-center gap-2 rounded-button px-3 type-body text-fg-secondary duration-fast hover:bg-sunken hover:text-fg-primary aria-[current=page]:bg-accent-subtle aria-[current=page]:font-semibold aria-[current=page]:text-accent-fg"
              >
                <Icon aria-hidden size={20} strokeWidth={1.5} />
                {label}
              </Link>
            </li>
          );
        })}
      </ul>
      <div className="flex items-start gap-2 rounded-card border border-subtle bg-canvas p-3">
        <History aria-hidden size={16} strokeWidth={1.5} className="mt-0.5 shrink-0 text-fg-muted" />
        <div>
          <p className="type-caption text-fg-primary">Audit trail on</p>
          <p className="type-caption text-fg-muted">Every change is recorded with who, when and why.</p>
        </div>
      </div>
    </nav>
  );
}
