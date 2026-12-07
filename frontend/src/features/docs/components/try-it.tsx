import { ExternalLink, Play } from "lucide-react";
import type { ReactNode } from "react";

import { buttonClass } from "./button-styles";

/** <TryIt href> (Docs/TryIt 73:1010). The public demo plant doesn't exist yet (components.md), so
 *  the recording variant ships first: a still of the screen with a play mark, captioned
 *  "Demo plant coming soon". Flip DEMO_PLANT_LIVE when the sandbox exists to get the button
 *  variant from Figma. Server component; no JS needed for either variant. */
const DEMO_PLANT_LIVE = false;

/** Mono title for the still, read from the demo path: /demo/ncrs/NCR-…/investigation → "NCR-… · Investigation". */
function stillTitle(href?: string): string {
  const parts = (href ?? "").split("/").filter(Boolean);
  const ncr = parts.find((p) => p.startsWith("NCR-"));
  const tail = parts.at(-1);
  const screen = tail && tail !== ncr && tail !== "ncrs" && tail !== "demo" ? tail[0]?.toUpperCase() + tail.slice(1) : "Overview";
  return ncr ? `${ncr} · ${screen}` : "Demo plant";
}

export function TryIt({ href, children }: { href?: string; children?: ReactNode }) {
  if (DEMO_PLANT_LIVE && href) {
    return (
      <div className="flex max-w-docs-content flex-col items-start gap-2">
        <a href={href} target="_blank" rel="noopener" className={buttonClass("secondary", "gap-2")}>
          {children}
          <ExternalLink aria-hidden size={16} strokeWidth={1.5} />
          <span className="sr-only">(opens in a new tab)</span>
        </a>
        <p className="type-docs-caption text-fg-muted">
          Demo plant — fake data. Opens Demo Brackets (fake), Plant 1 · Line 3, in a new tab. Nothing you do there is saved.
        </p>
      </div>
    );
  }

  return (
    <figure className="flex max-w-docs-content flex-col gap-2">
      <div
        role="img"
        aria-label={`Screen recording of ${stillTitle(href)} in the demo plant. ${typeof children === "string" ? children : ""}`.trim()}
        className="relative flex h-75 flex-col gap-3 overflow-hidden rounded-card border border-subtle bg-sunken p-5"
      >
        <p className="type-docs-code text-fg-secondary">{stillTitle(href)}</p>
        <span className="h-2.5 w-3/5 rounded-docs-inline bg-subtle" />
        <span className="h-2.5 w-4/5 rounded-docs-inline bg-subtle" />
        <span className="h-2.5 w-2/5 rounded-docs-inline bg-subtle" />
        <span className="mt-2 h-20 w-full rounded-input border border-subtle bg-surface" />
        <span className="absolute inset-0 flex items-center justify-center">
          <span className="flex size-14 items-center justify-center rounded-full border border-default bg-raised text-fg-primary shadow-overlay">
            <Play aria-hidden size={22} strokeWidth={1.5} className="translate-x-0.5" />
          </span>
        </span>
        <span className="absolute right-4 bottom-4 rounded-input bg-raised px-2 py-0.5 type-docs-code text-fg-secondary">0:42</span>
      </div>
      <figcaption className="type-docs-caption text-fg-muted">
        {children ? <span className="text-fg-secondary">{children}</span> : null}
        {children ? " · " : null}Screen recording · Demo plant coming soon
      </figcaption>
    </figure>
  );
}
