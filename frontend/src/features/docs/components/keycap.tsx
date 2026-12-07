import type { ReactNode } from "react";

/** Keycap (Top bar, Part panel, Search footer, quiz options): Plex Mono 13/20 in a 1 px box. */
export function Keycap({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <kbd
      className={`inline-flex items-center justify-center rounded-input border border-default px-2 type-docs-code text-fg-muted ${className}`}
    >
      {children}
    </kbd>
  );
}
