"use client";

import { CircleCheck, Link as LinkIcon, TriangleAlert, X, type LucideIcon } from "lucide-react";
import { useEffect, useRef, useState } from "react";

/** Docs/Toast (Figma 68:305; Link copied 96:11149). A Signal overlay surface (bg-raised,
 *  border-default, rounded-card, shadow-toast), 400 wide, at the bottom left. It shows an icon, a
 *  line and a muted second line, plus a close X. role=status, so screen readers announce it
 *  politely. It hides itself after `duration` (6 s by default; 0 keeps it until closed), and the
 *  timer pauses while the pointer or focus is on it (WCAG 2.2.1). It fades in with starting:
 *  (opacity + 4 px). Same props as Rohan's interim copy. */
export type ToastKind = "saved-visitor" | "saved-signed-in" | "storage-blocked" | "link-copied";

const TOAST: Record<ToastKind, { title: string; detail?: string; Icon: LucideIcon; tone: string }> = {
  "saved-visitor": { title: "Progress saved in this browser.", detail: "Sign in to keep it on any device.", Icon: CircleCheck, tone: "text-success-fg" },
  "saved-signed-in": { title: "Progress saved to your account.", Icon: CircleCheck, tone: "text-success-fg" },
  "storage-blocked": { title: "Progress can't be saved in this browser.", detail: "You can still read and take every quiz.", Icon: TriangleAlert, tone: "text-warning-fg" },
  "link-copied": { title: "Link copied", detail: "Paste it to share this term.", Icon: LinkIcon, tone: "text-success-fg" },
};

export function Toast({ kind, onDone, duration = 6000 }: { kind: ToastKind; onDone?: () => void; duration?: number }) {
  const [paused, setPaused] = useState(false);
  const done = useRef(onDone);
  useEffect(() => {
    done.current = onDone;
  }, [onDone]);
  useEffect(() => {
    if (!duration || paused) return;
    const t = setTimeout(() => done.current?.(), duration);
    return () => clearTimeout(t);
  }, [duration, paused, kind]);

  const t = TOAST[kind];
  return (
    <div
      role="status"
      onPointerEnter={() => setPaused(true)}
      onPointerLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={() => setPaused(false)}
      className="fixed bottom-6 left-6 z-40 flex w-100 max-w-[calc(100vw-32px)] items-start gap-3 rounded-card border border-default bg-raised px-4 py-3 shadow-toast transition duration-base ease-docs-out starting:translate-y-1 starting:opacity-0 max-sm:right-4 max-sm:bottom-4 max-sm:left-4"
    >
      <t.Icon aria-hidden size={16} strokeWidth={1.5} className={`mt-[3px] shrink-0 ${t.tone}`} />
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <p className="!m-0 type-docs-small text-fg-primary">{t.title}</p>
        {t.detail ? <p className="!m-0 type-docs-caption text-fg-muted">{t.detail}</p> : null}
      </div>
      {onDone ? (
        <button
          type="button"
          aria-label="Dismiss"
          onClick={onDone}
          className="-m-1.5 inline-flex size-7 shrink-0 items-center justify-center rounded-input text-fg-muted transition-colors duration-fast hover:text-fg-primary [[data-density=floor]_&]:size-docs-target"
        >
          <X aria-hidden size={16} strokeWidth={1.5} />
        </button>
      ) : null}
    </div>
  );
}
