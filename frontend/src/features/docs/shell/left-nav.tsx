"use client";

import { ArrowLeft, ChevronDown } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useId, useState } from "react";

import type { NavModel, NavPage, NavSection } from "./nav-model";

/** Docs left nav: the three sections (Ruveqalabs docs, Quality intelligence, MES intelligence).
 *  Each section is a link to its landing page plus a disclosure (aria-expanded) with its groups
 *  and pages. The current page gets bar + weight + fill + aria-current (never colour alone).
 *  Used in the sticky rail (desk) and the drawer (floor, D13). */
export function DocsNavList({ model, onNavigate }: { model: NavModel; onNavigate?: () => void }) {
  const pathname = usePathname();
  return (
    <div className="flex flex-col gap-4">
      {model.map((s) => (
        <SectionBlock key={s.id} section={s} pathname={pathname} onNavigate={onNavigate} />
      ))}
    </div>
  );
}

const ROW =
  "relative flex min-h-docs-nav-row w-full items-center gap-2 rounded-input px-3 type-docs-small transition-colors duration-fast [[data-density=floor]_&]:type-docs-floor-body";
const CURRENT =
  "aria-[current=page]:bg-accent-subtle aria-[current=page]:font-semibold aria-[current=page]:text-accent-fg aria-[current=page]:before:absolute aria-[current=page]:before:inset-y-1 aria-[current=page]:before:left-0 aria-[current=page]:before:w-0.5 aria-[current=page]:before:rounded-full aria-[current=page]:before:bg-accent-bg";

function PageLinks({ pages, pathname, onNavigate }: { pages: NavPage[]; pathname: string; onNavigate?: () => void }) {
  return (
    <ul className="flex flex-col gap-0.5">
      {pages.map((p) => (
        <li key={p.href}>
          <Link
            href={p.href}
            onClick={onNavigate}
            aria-current={pathname === p.href ? "page" : undefined}
            className={`${ROW} ${CURRENT} py-1.25 text-fg-secondary hover:bg-sunken hover:text-fg-primary`}
          >
            <span className="flex-1 truncate">{p.title}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

function SectionBlock({ section: s, pathname, onNavigate }: { section: NavSection; pathname: string; onNavigate?: () => void }) {
  const [open, setOpen] = useState(true);
  const id = useId();
  return (
    <div className="flex flex-col gap-0.5">
      <div className="flex items-center gap-1">
        <Link
          href={s.href}
          onClick={onNavigate}
          aria-current={pathname === s.href ? "page" : undefined}
          className={`${ROW} ${CURRENT} flex-1 py-2 font-semibold text-fg-primary hover:bg-sunken`}
        >
          {s.label}
        </Link>
        <button
          type="button"
          aria-expanded={open}
          aria-controls={id}
          aria-label={`${open ? "Hide" : "Show"} ${s.label} pages`}
          onClick={() => setOpen((o) => !o)}
          className="flex size-8 shrink-0 items-center justify-center rounded-input text-fg-muted transition-colors duration-fast hover:bg-sunken hover:text-fg-primary"
        >
          <ChevronDown
            aria-hidden
            size={14}
            strokeWidth={1.5}
            className={`transition-transform duration-base ease-docs-out motion-reduce:transition-none ${open ? "" : "-rotate-90"}`}
          />
        </button>
      </div>
      <div id={id} className={`grid transition-[grid-template-rows] duration-base ease-docs-out motion-reduce:transition-none ${open ? "grid-rows-[1fr]" : "grid-rows-[0fr]"}`}>
        <div className={`flex min-h-0 flex-col gap-2 overflow-hidden transition-opacity duration-fast ${open ? "opacity-100" : "opacity-0"}`} inert={!open}>
          {s.groups.map((g) => (
            <div key={g.id} className="flex flex-col gap-0.5">
              <p className="px-3 pt-2 type-label text-fg-muted [[data-density=floor]_&]:type-floor-label">{g.label}</p>
              <PageLinks pages={g.pages} pathname={pathname} onNavigate={onNavigate} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/** The sticky 264 px rail (desk). On a guide it lists that guide's topic only, with a way back to
 *  All guides; section pages keep the full list. Hidden in floor density, where the drawer takes over. */
export function DocsLeftNav({ model }: { model: NavModel }) {
  const pathname = usePathname();
  const topic = model.flatMap((s) => s.groups).find((g) => g.pages.some((p) => p.href === pathname));
  return (
    <nav
      aria-label="Docs"
      className={`sticky top-docs-topbar h-[calc(100dvh-var(--docs-topbar-h))] w-docs-nav shrink-0 overflow-y-auto px-3 [[data-density=floor]_&]:hidden ${topic ? "py-10" : "border-r border-subtle py-6"}`}
    >
      {topic ? (
        <div className="flex flex-col gap-4">
          <AllGuides />
          <div className="flex flex-col gap-1">
            <p className="px-3 pb-1 type-docs-h4 text-fg-primary">{topic.label}</p>
            <PageLinks pages={topic.pages} pathname={pathname} />
          </div>
        </div>
      ) : (
        <DocsNavList model={model} />
      )}
    </nav>
  );
}

export function AllGuides({ className = "px-3" }: { className?: string }) {
  return (
    <Link href="/docs/guides" className={`flex min-h-11 items-center gap-2 self-start rounded-input type-docs-small text-fg-secondary hover:text-fg-primary ${className}`}>
      <ArrowLeft aria-hidden size={16} strokeWidth={1.5} />
      All guides
    </Link>
  );
}
