import type { ReactNode } from "react";

/** Shared frame for every playground (Docs/Playground 75:1200): card, "PLAYGROUND · NAME"
 *  label, one-line task, "Sample data" chip, then the body; caption under the card. */
export function PlaygroundShell({
  kind,
  title,
  caption,
  wide,
  children,
}: {
  kind: string;
  title: string;
  caption?: string;
  wide?: boolean;
  children: ReactNode;
}) {
  return (
    <figure
      data-playground={kind}
      className={`flex flex-col gap-3 ${wide ? "w-full max-w-full min-[1360px]:w-docs-wide min-[1360px]:max-w-none [[data-density=floor]_&]:w-full" : "w-full max-w-docs-content"}`}
    >
      <div className="flex flex-col gap-6 rounded-card border border-subtle bg-surface p-6">
        <header className="flex flex-wrap items-start gap-3">
          <div className="flex min-w-0 flex-1 flex-col gap-1">
            <p className="!m-0 type-label text-fg-muted">Playground · {kind}</p>
            <p className="!m-0 type-docs-h4 text-fg-primary">{title}</p>
          </div>
          <span className="rounded-full border border-default bg-canvas px-2.5 py-0.5 type-docs-caption text-fg-secondary">Sample data</span>
        </header>
        {children}
      </div>
      {caption ? <figcaption className="type-docs-caption text-fg-muted">{caption}</figcaption> : null}
    </figure>
  );
}

/** A labelled stat box (type-docs-stat on bg-canvas). */
export function Stat({ label, value, tone }: { label: string; value: ReactNode; tone?: "danger" | "success" }) {
  const colour = tone === "danger" ? "text-danger-fg" : tone === "success" ? "text-success-fg" : "text-fg-primary";
  return (
    <div className="flex min-w-40 flex-1 flex-col gap-1 rounded-button border border-subtle bg-canvas px-4 py-3">
      <span className="type-docs-caption text-fg-muted">{label}</span>
      <span className={`type-docs-stat ${colour}`}>{value}</span>
    </div>
  );
}
