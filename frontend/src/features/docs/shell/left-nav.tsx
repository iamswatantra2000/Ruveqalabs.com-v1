"use client";

import { ChevronDown, Circle, CircleCheck, CircleDashed, Contrast } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useId, useState } from "react";

import { lessonStatusOf, useProgress } from "@/features/docs/progress/store";

import type { NavLesson, NavModel, NavSection } from "./nav-model";

/** Docs/Left nav (Figma 67:904): groups are disclosure buttons (aria-expanded), sections are
 *  links, the current page gets bar + weight + fill + aria-current (never colour alone).
 *  On a lesson page the Learn section lists the 10 lessons with a status glyph whose word is in
 *  the accessible name ("The 8D method, D0 to D8, done"). Used in the sticky rail (desk) and the
 *  drawer (floor, D13). */
export function DocsNavList({ model, onNavigate }: { model: NavModel; onNavigate?: () => void }) {
  const pathname = usePathname();
  return (
    <div className="flex flex-col gap-5">
      {model.map(({ group, sections }) => (
        <NavGroupBlock key={group} label={group} sections={sections} pathname={pathname} onNavigate={onNavigate} />
      ))}
    </div>
  );
}

function NavGroupBlock({
  label,
  sections,
  pathname,
  onNavigate,
}: {
  label: string;
  sections: NavSection[];
  pathname: string;
  onNavigate?: () => void;
}) {
  const [open, setOpen] = useState(true);
  const id = useId();
  return (
    <div className="flex flex-col gap-0.5">
      <button
        type="button"
        aria-expanded={open}
        aria-controls={id}
        onClick={() => setOpen((o) => !o)}
        className="flex items-center justify-between rounded-input px-3 py-2 type-label [[data-density=floor]_&]:min-h-docs-nav-row text-fg-muted transition-colors duration-fast hover:text-fg-primary [[data-density=floor]_&]:type-floor-label"
      >
        {label}
        <ChevronDown
          aria-hidden
          size={14}
          strokeWidth={1.5}
          className={`transition-transform duration-base ease-docs-out motion-reduce:transition-none ${open ? "" : "-rotate-90"}`}
        />
      </button>
      <div id={id} className={`grid transition-[grid-template-rows] duration-base ease-docs-out motion-reduce:transition-none ${open ? "grid-rows-[1fr]" : "grid-rows-[0fr]"}`}>
        <ul className={`flex min-h-0 flex-col gap-0.5 overflow-hidden transition-opacity duration-fast ${open ? "opacity-100" : "opacity-0"}`} inert={!open}>
          {sections.map((s) => (
            <li key={s.id}>
              <SectionRow section={s} pathname={pathname} onNavigate={onNavigate} />
              {s.lessons.length > 0 && pathname.startsWith("/docs/learn/") ? (
                <ul className="mt-0.5 flex flex-col gap-0.5">
                  {s.lessons.map((l) => (
                    <li key={l.order}>
                      <LessonRow lesson={l} current={pathname === l.href} onNavigate={onNavigate} />
                    </li>
                  ))}
                </ul>
              ) : null}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

const ROW =
  "relative flex min-h-docs-nav-row w-full items-center gap-2 rounded-input px-3 type-docs-small transition-colors duration-fast [[data-density=floor]_&]:type-docs-floor-body";
const CURRENT =
  "aria-[current=page]:bg-accent-subtle aria-[current=page]:font-semibold aria-[current=page]:text-accent-fg aria-[current=page]:before:absolute aria-[current=page]:before:inset-y-1 aria-[current=page]:before:left-0 aria-[current=page]:before:w-0.5 aria-[current=page]:before:rounded-full aria-[current=page]:before:bg-accent-bg";

function sectionIsCurrent(s: NavSection, pathname: string): boolean {
  if (s.id === "learn") return pathname === "/docs/learn";
  return pathname === `/docs/${s.id}` || pathname.startsWith(`/docs/${s.id}/`);
}

function SectionRow({ section: s, pathname, onNavigate }: { section: NavSection; pathname: string; onNavigate?: () => void }) {
  const current = sectionIsCurrent(s, pathname);
  const muted = s.soon && !current;
  if (!s.href) {
    // Product guide sections have no pages yet: shown for orientation, not a dead link.
    return (
      <span className={`${ROW} py-2 text-fg-secondary`}>
        <span className="flex-1 truncate">{s.label}</span>
        <span className="sr-only">, pages coming soon</span>
      </span>
    );
  }
  return (
    <Link
      href={s.href}
      onClick={onNavigate}
      aria-current={current ? "page" : undefined}
      className={`${ROW} ${CURRENT} py-2 ${muted ? "text-fg-muted" : "text-fg-secondary"} hover:bg-sunken hover:text-fg-primary`}
    >
      <span className="flex-1 truncate">{s.label}</span>
      {muted ? (
        <span className="rounded-full border border-default px-2 py-px type-docs-caption text-fg-muted">
          Soon<span className="sr-only">: coming soon</span>
        </span>
      ) : null}
    </Link>
  );
}

const GLYPH = {
  done: { Icon: CircleCheck, cls: "text-success-fg", word: "done" },
  "in-progress": { Icon: Contrast, cls: "text-accent-fg", word: "in progress" },
  "not-started": { Icon: Circle, cls: "text-fg-muted", word: "not started" },
  soon: { Icon: CircleDashed, cls: "text-fg-muted", word: "coming soon" },
} as const;

function LessonRow({ lesson, current, onNavigate }: { lesson: NavLesson; current: boolean; onNavigate?: () => void }) {
  const progress = useProgress();
  const key = lesson.href ? lessonStatusOf(progress, lesson.href) : "soon";
  const g = GLYPH[key];
  const inner = (
    <>
      <g.Icon aria-hidden size={14} strokeWidth={1.5} className={`shrink-0 ${g.cls}`} />
      <span className="flex-1 truncate">{lesson.title}</span>
      <span className="sr-only">, {g.word}</span>
    </>
  );
  if (!lesson.href) {
    return <span className={`${ROW} py-1.25 pl-8 text-fg-muted`}>{inner}</span>;
  }
  return (
    <Link
      href={lesson.href}
      onClick={onNavigate}
      aria-current={current ? "page" : undefined}
      className={`${ROW} ${CURRENT} py-1.25 pl-8 text-fg-secondary hover:bg-sunken hover:text-fg-primary`}
    >
      {inner}
    </Link>
  );
}

/** The sticky 264 px rail (desk). Hidden in floor density, where the drawer takes over. */
export function DocsLeftNav({ model }: { model: NavModel }) {
  return (
    <nav
      aria-label="Docs"
      className="sticky top-docs-topbar h-[calc(100dvh-var(--docs-topbar-h))] w-docs-nav shrink-0 overflow-y-auto border-r border-subtle px-3 py-6 [[data-density=floor]_&]:hidden"
    >
      <DocsNavList model={model} />
    </nav>
  );
}
