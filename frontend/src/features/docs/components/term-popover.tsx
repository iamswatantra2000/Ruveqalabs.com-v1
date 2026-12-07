"use client";

import { ArrowRight, X } from "lucide-react";
import { useCallback, useEffect, useId, useLayoutEffect, useRef, useState, type ReactNode } from "react";

import { useHydrated } from "./use-hydrated";

/** Docs/Term + Docs/Term popover (Figma 69:1557, 69:1586).
 *  - Without JS: a dotted link to the glossary entry.
 *  - Laptop (mouse): opens 300 ms after hover; 0 ms if another term closed within 400 ms (peer
 *    rule). Pointer can travel into the popover (hoverable), it stays until the pointer leaves
 *    both, Esc closes it without moving the pointer (WCAG 1.4.13).
 *  - Keyboard: Enter/Space toggles; focus moving out closes it. Tab from the term reaches
 *    "Open in glossary" because the popover sits right after the term in the DOM.
 *  - Touch / floor: tap toggles a toggletip with a close button (Mode=Touch).
 *  Position: under the term, clamped to the viewport with an 8 px safe margin (and the device's
 *  safe-area insets), flipped above when there is no room below. Native `popover` (top layer). */
const OPEN_DELAY = 300;
const PEER_WINDOW = 400;
const CLOSE_GRACE = 120;
let lastClosedAt = 0;

type Mode = "desk" | "touch";

export function TermPopover({
  id,
  term,
  definition,
  children,
}: {
  id: string;
  term: string;
  definition: string;
  children?: ReactNode;
}) {
  const hydrated = useHydrated();
  const popId = useId();
  const triggerRef = useRef<HTMLButtonElement>(null);
  const popRef = useRef<HTMLSpanElement>(null);
  const openTimer = useRef<number | undefined>(undefined);
  const closeTimer = useRef<number | undefined>(undefined);
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState<Mode>("desk");
  const [pos, setPos] = useState<{ top: number; left: number; above: boolean } | null>(null);

  const clearTimers = () => {
    window.clearTimeout(openTimer.current);
    window.clearTimeout(closeTimer.current);
  };

  const show = useCallback((m: Mode) => {
    window.clearTimeout(closeTimer.current);
    setMode(m);
    setOpen(true);
  }, []);

  const hide = useCallback(() => {
    clearTimers();
    setOpen((was) => {
      if (was) lastClosedAt = Date.now();
      return false;
    });
  }, []);

  // Native popover in the top layer; keep it in sync with `open`.
  useEffect(() => {
    const el = popRef.current;
    if (!el) return;
    if (open && !el.matches(":popover-open")) el.showPopover();
    if (!open && el.matches(":popover-open")) el.hidePopover();
  }, [open]);

  // Position under the term (above if no room), clamped to the viewport and safe areas.
  useLayoutEffect(() => {
    if (!open) return;
    const place = () => {
      const t = triggerRef.current?.getBoundingClientRect();
      const p = popRef.current;
      if (!t || !p) return;
      const margin = 8;
      const w = p.offsetWidth;
      const h = p.offsetHeight;
      const left = Math.min(Math.max(margin, t.left), window.innerWidth - w - margin);
      const roomBelow = window.innerHeight - t.bottom;
      const above = roomBelow < h + margin * 2 && t.top > h + margin * 2;
      setPos({ left, top: above ? t.top - h - 8 : t.bottom + 8, above });
    };
    place();
    window.addEventListener("resize", place);
    window.addEventListener("scroll", place, true);
    return () => {
      window.removeEventListener("resize", place);
      window.removeEventListener("scroll", place, true);
    };
  }, [open]);

  // Esc closes from anywhere (pointer may still be over the term); outside tap closes the toggletip.
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      hide();
      if (mode === "touch") triggerRef.current?.focus();
    };
    const onDown = (e: PointerEvent) => {
      const target = e.target as Node;
      if (triggerRef.current?.contains(target) || popRef.current?.contains(target)) return;
      hide();
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("pointerdown", onDown);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("pointerdown", onDown);
    };
  }, [open, mode, hide]);

  useEffect(() => clearTimers, []);

  const href = `/docs/reference/glossary#${id}`;
  const termClass =
    "rounded-docs-inline border-b border-dashed px-px transition-colors duration-fast ease-docs-out";

  if (!hydrated) {
    return (
      <a href={href} className={`${termClass} border-control text-fg-primary no-underline`}>
        {children}
      </a>
    );
  }

  const onPointerEnter = (e: React.PointerEvent) => {
    if (e.pointerType !== "mouse") return;
    window.clearTimeout(closeTimer.current);
    if (open) return;
    const delay = Date.now() - lastClosedAt < PEER_WINDOW ? 0 : OPEN_DELAY;
    openTimer.current = window.setTimeout(() => show("desk"), delay);
  };
  const onPointerLeave = (e: React.PointerEvent) => {
    if (e.pointerType !== "mouse") return;
    window.clearTimeout(openTimer.current);
    if (mode === "touch") return;
    closeTimer.current = window.setTimeout(hide, CLOSE_GRACE);
  };

  return (
    <span className="relative inline">
      <button
        ref={triggerRef}
        type="button"
        aria-expanded={open}
        aria-controls={popId}
        aria-describedby={open ? popId : undefined}
        onPointerEnter={onPointerEnter}
        onPointerLeave={onPointerLeave}
        onPointerUp={(e) => {
          if (e.pointerType === "mouse") return;
          if (open) hide();
          else show("touch");
        }}
        onClick={(e) => {
          // Keyboard (detail 0) and mouse clicks toggle; touch is handled on pointerup.
          if (e.detail !== 0 && !open) {
            show("desk");
            return;
          }
          if (e.detail === 0) {
            if (open) hide();
            else show("desk");
          }
        }}
        onBlur={(e) => {
          if (popRef.current?.contains(e.relatedTarget as Node)) return;
          if (mode === "desk") closeTimer.current = window.setTimeout(hide, CLOSE_GRACE);
        }}
        className={`${termClass} cursor-help font-[inherit] text-[length:inherit] leading-[inherit] ${
          open
            ? "border-accent-fg bg-accent-subtle text-accent-fg"
            : "border-control text-fg-primary hover:border-accent-fg hover:text-accent-fg"
        }`}
      >
        {children}
      </button>
      <span
        ref={popRef}
        id={popId}
        role={mode === "touch" ? "dialog" : "tooltip"}
        aria-label={mode === "touch" ? term : undefined}
        popover="manual"
        onPointerEnter={(e) => {
          if (e.pointerType === "mouse") window.clearTimeout(closeTimer.current);
        }}
        onPointerLeave={(e) => {
          if (e.pointerType === "mouse" && mode === "desk") closeTimer.current = window.setTimeout(hide, CLOSE_GRACE);
        }}
        onBlur={(e) => {
          const next = e.relatedTarget as Node | null;
          if (popRef.current?.contains(next) || triggerRef.current?.contains(next)) return;
          if (mode === "desk") hide();
        }}
        style={pos ? { top: pos.top, left: pos.left } : undefined}
        className={`fixed m-0 w-80 max-w-[calc(100vw-16px-env(safe-area-inset-left)-env(safe-area-inset-right))] flex-col gap-2 rounded-overlay border border-default bg-raised p-4 text-left shadow-overlay [&:popover-open]:flex ${
          pos?.above ? "origin-bottom-left" : "origin-top-left"
        } transition-[opacity,transform] duration-base ease-docs-out starting:scale-96 starting:opacity-0 ${
          pos?.above ? "starting:translate-y-1" : "starting:-translate-y-1"
        }`}
      >
        <span className="flex items-start gap-2">
          <span className="flex-1 type-docs-h4 text-fg-primary">{term}</span>
          {mode === "touch" ? (
            <button
              type="button"
              aria-label="Close definition"
              onClick={() => {
                hide();
                triggerRef.current?.focus();
              }}
              className="-m-3 inline-flex size-docs-target items-center justify-center rounded-button text-fg-muted hover:text-fg-primary"
            >
              <X aria-hidden size={16} strokeWidth={1.5} />
            </button>
          ) : null}
        </span>
        <span className="block type-docs-small text-fg-secondary">{definition}</span>
        <a
          href={href}
          className="inline-flex min-h-6 items-center gap-1 self-start type-docs-button text-accent-fg no-underline hover:underline"
        >
          Open in glossary
          <ArrowRight aria-hidden size={14} strokeWidth={1.5} />
        </a>
      </span>
    </span>
  );
}
