import { Info, Sparkles, Target, TriangleAlert } from "lucide-react";
import type { ReactNode } from "react";

import type { CalloutType } from "@/features/docs/content/types";

/** Docs/Callout (Figma 69:1545), from `> [!NOTE]` / `[!TIP]` / `[!WARNING]` / `[!AI]` (remark-docs).
 *  Note and Tip are neutral (Tip only tints its icon), Warning uses warning tokens + icon + word,
 *  AI uses Iris + the "AI" chip. `[!TODO]` is dev only (the plugin removes it in production) and
 *  renders dashed. Static: no entrance motion (motion-spec). Server component. */
const TONE: Record<CalloutType, string> = {
  note: "border-subtle bg-surface",
  tip: "border-subtle bg-surface",
  warning: "border-warning-border bg-warning-bg",
  ai: "border-ai-border bg-ai-bg",
  todo: "border-dashed border-strong bg-sunken",
};

function Heading({ type, title }: { type: CalloutType; title?: string }) {
  switch (type) {
    case "ai":
      return (
        <span className="flex items-center gap-2">
          <span className="rounded-full border border-ai-border bg-ai-bg px-2 py-px type-label text-ai-fg">AI</span>
          <span className="type-docs-button text-ai-fg">{title ?? "What the AI does, and what you decide"}</span>
        </span>
      );
    case "warning":
      return <span className="type-docs-button text-warning-fg">{title ?? "Warning"}</span>;
    case "todo":
      return <span className="type-docs-button text-fg-muted">TODO (dev only)</span>;
    default:
      return <span className="type-docs-button text-fg-primary">{title ?? (type === "tip" ? "Tip" : "Note")}</span>;
  }
}

function Icon({ type }: { type: CalloutType }) {
  const props = { "aria-hidden": true, size: 16, strokeWidth: 1.5 } as const;
  if (type === "tip") return <Target {...props} className="text-accent-fg" />;
  if (type === "warning") return <TriangleAlert {...props} className="text-warning-fg" />;
  if (type === "ai") return <Sparkles {...props} className="text-ai-fg" />;
  return <Info {...props} className="text-fg-muted" />;
}

export function Callout({ type = "note", title, children }: { type?: CalloutType; title?: string; children?: ReactNode }) {
  return (
    <aside
      role="note"
      className={`not-prose flex max-w-docs-content items-start gap-3 rounded-card border px-5 py-4 ${TONE[type]}`}
    >
      <span className="flex shrink-0 pt-1">
        <Icon type={type} />
      </span>
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <Heading type={type} title={title} />
        <div className="type-docs-small text-fg-secondary [&_p+p]:mt-2 [&_strong]:text-fg-primary">{children}</div>
      </div>
    </aside>
  );
}
