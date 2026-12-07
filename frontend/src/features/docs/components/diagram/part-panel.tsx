"use client";

import { ArrowLeft, ArrowRight } from "lucide-react";
import type { ReactNode } from "react";

import { Keycap } from "../keycap";

/** Docs/Part panel (74:1120). Beside the canvas on a laptop (288 wide); full width below it in
 *  floor density, with a larger title, 48 px arrows and no keyboard hint. Live region so a
 *  screen reader hears the new part when the selection moves. */
export function PartPanel({
  id,
  index,
  total,
  title,
  body,
  onMove,
}: {
  id: string;
  index: number;
  total: number;
  title: string;
  body: ReactNode;
  onMove: (delta: -1 | 1) => void;
}) {
  const arrow =
    "inline-flex size-docs-target items-center justify-center rounded-button border border-default bg-surface text-fg-secondary transition-colors duration-fast hover:border-control hover:text-fg-primary disabled:opacity-45";
  return (
    <section
      id={id}
      aria-live="polite"
      className="flex min-w-0 grow basis-docs-part-panel flex-col gap-3 rounded-card border border-default bg-raised p-5"
    >
      <h3 className="!m-0 type-docs-h4 text-fg-primary [[data-density=floor]_&]:type-docs-h3">{title}</h3>
      <div className="flex-1 type-docs-small text-fg-secondary [&_code]:type-docs-code [&>*+*]:mt-2">{body}</div>
      <div className="flex items-center gap-2 border-t border-subtle pt-3">
        <span className="flex-1 type-docs-caption text-fg-muted">
          {index + 1} of {total}
        </span>
        <button type="button" className={arrow} onClick={() => onMove(-1)} aria-label="Previous part">
          <ArrowLeft aria-hidden size={16} strokeWidth={1.5} />
        </button>
        <button type="button" className={arrow} onClick={() => onMove(1)} aria-label="Next part">
          <ArrowRight aria-hidden size={16} strokeWidth={1.5} />
        </button>
        <span className="hidden items-center gap-1 type-docs-caption text-fg-muted md:inline-flex [[data-density=floor]_&]:hidden" aria-hidden>
          <Keycap>←</Keycap>
          <Keycap>→</Keycap>
          to move
        </span>
      </div>
    </section>
  );
}
