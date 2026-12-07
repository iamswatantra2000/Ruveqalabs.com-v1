"use client";

import { ChevronDown } from "lucide-react";
import { useEffect, useState } from "react";

import type { Heading } from "@/features/docs/content/types";

/** Wide figures (1008 px: Diagram, Playground) run under the TOC column. They mark themselves
 *  with `data-docs-wide` (contract with Nisha); the TOC fades out and becomes `invisible` (not focusable, not clickable, out of the a11y tree) while one is on screen. */
const WIDE = "[data-docs-wide], [data-diagram], [data-playground]";

/** Active heading = the last h2/h3 whose top has passed 30 % of the viewport. */
function useScrollSpy(ids: string[]): string | undefined {
  const [active, setActive] = useState<string | undefined>(ids[0]);
  useEffect(() => {
    if (ids.length === 0) return;
    let frame = 0;
    const update = () => {
      const line = window.innerHeight * 0.3;
      let current = ids[0];
      for (const id of ids) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top <= line) current = id;
      }
      setActive(current);
    };
    const onScroll = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, [ids]);
  return active;
}

function useWideFigureInView(): boolean {
  const [inView, setInView] = useState(false);
  useEffect(() => {
    const figures = Array.from(document.querySelectorAll(WIDE));
    if (figures.length === 0) return;
    const visible = new Set<Element>();
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) visible.add(e.target);
          else visible.delete(e.target);
        }
        setInView(visible.size > 0);
      },
      // Only the band the sticky TOC occupies (below the top bar, top ~60 % of the screen).
      { rootMargin: "-56px 0px -40% 0px" },
    );
    figures.forEach((f) => io.observe(f));
    return () => io.disconnect();
  }, []);
  return inView;
}

/** Jump (no smooth scroll: reading surface, reduced-motion safe), then a short accent wash. */
function jumpTo(id: string) {
  const el = document.getElementById(id);
  if (!el) return;
  el.scrollIntoView({ block: "start" });
  history.replaceState(null, "", `#${id}`);
  el.setAttribute("data-docs-wash", "");
  setTimeout(() => el.removeAttribute("data-docs-wash"), 1200);
}

function TocList({ headings, active, onPick }: { headings: Heading[]; active?: string; onPick?: () => void }) {
  return (
    <ul className="flex flex-col border-l border-subtle">
      {headings.map((h) => {
        const on = h.id === active;
        return (
          <li key={h.id} className="relative">
            <a
              href={`#${h.id}`}
              aria-current={on ? "location" : undefined}
              onClick={(e) => {
                e.preventDefault();
                jumpTo(h.id);
                onPick?.();
              }}
              className={`-ml-px block border-l-2 py-1.25 type-docs-small transition-colors duration-fast ${h.depth === 3 ? "pl-6" : "pl-3.5"} ${
                on ? "border-accent-bg font-medium text-fg-primary" : "border-transparent text-fg-muted hover:text-fg-primary"
              } [[data-density=floor]_&]:min-h-docs-target [[data-density=floor]_&]:py-3 [[data-density=floor]_&]:type-docs-floor-body`}
            >
              {h.text}
            </a>
          </li>
        );
      })}
    </ul>
  );
}

/** Docs/TOC (Figma 67:1010), 224 px "On this page" with scroll-spy (bar + weight). Hidden in
 *  floor density (the disclosure below takes over) and below 1280 px. */
export function DocsToc({ headings }: { headings: Heading[] }) {
  const active = useScrollSpy(headings.map((h) => h.id));
  const hidden = useWideFigureInView();
  if (headings.length === 0) return null;
  return (
    <nav
      aria-label="On this page"
      className={`sticky top-[calc(var(--docs-topbar-h)+48px)] ml-4 hidden max-h-[calc(100dvh-var(--docs-topbar-h)-96px)] w-docs-toc shrink-0 self-start overflow-y-auto transition-[opacity,visibility] duration-base ease-docs-out motion-reduce:transition-none xl:block [[data-density=floor]_&]:hidden ${
        hidden ? "invisible opacity-0" : "visible opacity-100"
      }`}
    >
      <p className="mb-3 type-label text-fg-muted">On this page</p>
      <TocList headings={headings} active={active} />
    </nav>
  );
}

/** Floor (D13 90:783): "On this page · n sections" disclosure under the page header. */
export function TocDisclosure({ headings, defaultOpen = false }: { headings: Heading[]; defaultOpen?: boolean }) {
  const [open, setOpen] = useState(defaultOpen);
  const active = useScrollSpy(headings.map((h) => h.id));
  const h2 = headings.filter((h) => h.depth === 2).length;
  if (headings.length === 0) return null;
  return (
    <div className="hidden rounded-card border border-default bg-surface [[data-density=floor]_&]:block">
      <button
        type="button"
        aria-expanded={open}
        aria-controls="toc-disclosure"
        onClick={() => setOpen((o) => !o)}
        className="flex min-h-docs-target w-full items-center gap-3 px-4 py-3 text-left"
      >
        <span className="type-docs-floor-body text-fg-primary">On this page</span>
        <span className="flex-1 type-docs-small text-fg-muted">{h2} sections</span>
        <ChevronDown aria-hidden size={20} strokeWidth={1.5} className={`text-fg-secondary transition-transform duration-base ${open ? "rotate-180" : ""}`} />
      </button>
      <div id="toc-disclosure" hidden={!open} className="border-t border-subtle px-4 py-3">
        <TocList headings={headings} active={active} onPick={() => setOpen(false)} />
      </div>
    </div>
  );
}
