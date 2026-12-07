import type { ReactNode } from "react";

/** Shared SVG pieces for the code-drawn figures. Colours come from Signal tokens through
 *  fill-* / stroke-* utilities only. */
export function Canvas({ height, children }: { height: number; children: ReactNode }) {
  return (
    <svg aria-hidden viewBox={`0 0 648 ${height}`} className="pointer-events-none absolute inset-0 size-full" fill="none">
      <defs>
        <marker id="docs-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
          <path d="M0 0 L8 4 L0 8 z" className="fill-fg-muted" />
        </marker>
        <marker id="docs-arrow-accent" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
          <path d="M0 0 L8 4 L0 8 z" className="fill-accent-fg" />
        </marker>
      </defs>
      {children}
    </svg>
  );
}

export function Line({
  d,
  dashed,
  arrow,
  accent,
  delay = 0,
}: {
  d: string;
  dashed?: boolean;
  arrow?: boolean;
  accent?: boolean;
  delay?: number;
}) {
  return (
    <path
      d={d}
      strokeWidth={accent ? 2 : 1.5}
      strokeDasharray={dashed ? "4 4" : undefined}
      markerEnd={arrow ? `url(#${accent ? "docs-arrow-accent" : "docs-arrow"})` : undefined}
      className={`transition-colors duration-base ease-docs-out ${accent ? "stroke-accent-fg" : "stroke-default"}`}
      style={{ transitionDelay: `${delay}ms` }}
    />
  );
}

export function Label({
  x,
  y,
  children,
  mono,
  strong,
  anchor = "start",
  size = 12,
}: {
  x: number;
  y: number;
  children: ReactNode;
  mono?: boolean;
  strong?: boolean;
  anchor?: "start" | "middle" | "end";
  size?: number;
}) {
  return (
    <text
      x={x}
      y={y}
      textAnchor={anchor}
      dominantBaseline="hanging"
      fontSize={size}
      className={`${mono ? "font-mono" : "font-sans"} ${strong ? "fill-fg-secondary font-semibold" : "fill-fg-muted"}`}
    >
      {children}
    </text>
  );
}
