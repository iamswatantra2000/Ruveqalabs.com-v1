"use client";

import { useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";

import { useHydrated } from "../use-hydrated";
import { FIGURES, type FigureName } from "./figures";
import { PartList } from "./part-list";
import { PartPanel } from "./part-panel";

type DiagramPart = { id: string; title: string; body: ReactNode };

/** Interactive figure: parts are buttons in one tab stop (roving tabindex); ←/→ (and ↑/↓) move
 *  and select, Home/End jump; the first part is selected on load. The panel shows the selected
 *  part. Card 1008 wide = 648 canvas + 288 panel; it wraps the panel below when narrower (the
 *  canvas then scales to the column, down to 480 px, then scrolls), and always puts it below in
 *  floor density. Part boxes are placed in percent of the 648-wide Figma canvas. */
export function DiagramClient({ name, parts }: { name?: FigureName; parts: DiagramPart[] }) {
  const hydrated = useHydrated();
  const [index, setIndex] = useState(0);
  const refs = useRef(new Map<string, HTMLButtonElement>());
  const panelId = useId();

  const figure = name ? FIGURES[name] : undefined;
  if (!hydrated || !figure || parts.length === 0) {
    return (
      <figure data-diagram={name} className="flex w-full max-w-full min-[1360px]:w-docs-wide min-[1360px]:max-w-none flex-col gap-3 [[data-density=floor]_&]:w-full">
        <div className="rounded-card border border-subtle bg-surface p-6">
          <PartList parts={parts} />
        </div>
        {figure ? <figcaption className="type-docs-caption text-fg-muted">{figure.caption}</figcaption> : null}
      </figure>
    );
  }

  const current = parts[Math.min(index, parts.length - 1)] ?? parts[0];
  if (!current) return null;
  const go = (i: number, focus: boolean) => {
    const n = parts.length;
    const next = ((i % n) + n) % n;
    setIndex(next);
    const id = parts[next]?.id;
    if (focus && id) refs.current.get(id)?.focus();
  };
  const onKeyDown = (e: KeyboardEvent) => {
    const map: Record<string, number> = {
      ArrowRight: index + 1,
      ArrowDown: index + 1,
      ArrowLeft: index - 1,
      ArrowUp: index - 1,
      Home: 0,
      End: parts.length - 1,
    };
    const to = map[e.key];
    if (to === undefined) return;
    e.preventDefault();
    go(to, true);
  };

  const Art = figure.Art;
  return (
    <figure data-diagram={name} className="flex w-full max-w-full min-[1360px]:w-docs-wide min-[1360px]:max-w-none flex-col gap-3 [[data-density=floor]_&]:w-full">
      <div className="flex flex-wrap gap-6 rounded-card border border-subtle bg-surface p-6 [[data-density=floor]_&]:flex-col">
        <div className="min-w-0 grow-[999] basis-120 overflow-x-auto">
          <div
            className="relative w-full max-w-162 min-w-120 rounded-button bg-sunken bg-[radial-gradient(var(--border-subtle)_1px,transparent_1px)] bg-size-[24px_24px]"
            style={{ aspectRatio: `648 / ${figure.height}` }}
          >
            <Art selected={current.id} />
            <div role="group" aria-label={figure.label} onKeyDown={onKeyDown}>
              {parts.map((p, i) => {
                const box = figure.parts[p.id];
                if (!box) return null;
                const selected = p.id === current.id;
                const onPath = !selected && (figure.lit?.(current.id).includes(p.id) ?? false);
                return (
                  <button
                    key={p.id}
                    ref={(el) => {
                      if (el) refs.current.set(p.id, el);
                      else refs.current.delete(p.id);
                    }}
                    type="button"
                    tabIndex={selected ? 0 : -1}
                    aria-pressed={selected}
                    aria-controls={panelId}
                    onClick={() => go(i, false)}
                    className={`absolute flex items-center justify-center rounded-input border transition-colors duration-fast ease-docs-out ${
                      selected
                        ? "border-accent-bg bg-accent-subtle text-fg-primary outline-1 -outline-offset-2 outline-accent-bg"
                        : onPath
                          ? "border-accent-fg bg-surface text-fg-primary"
                          : "border-control bg-canvas text-fg-secondary hover:border-strong hover:text-fg-primary"
                    }`}
                    style={{
                      left: `${(box.x / 648) * 100}%`,
                      top: `${(box.y / figure.height) * 100}%`,
                      width: `${(box.w / 648) * 100}%`,
                      height: `${(box.h / figure.height) * 100}%`,
                    }}
                  >
                    {box.content}
                    {/* Name = visible text + part title (WCAG 2.5.3: the visible label stays in the name). */}
                    <span className="sr-only">, {p.title}</span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
        <PartPanel id={panelId} index={index} total={parts.length} title={current.title} body={current.body} onMove={(d) => go(index + d, false)} />
      </div>
      <figcaption className="type-docs-caption text-fg-muted">{figure.caption}</figcaption>
    </figure>
  );
}
