"use client";

import { ArrowRight } from "lucide-react";
import Image from "next/image";
import { useCallback, useEffect, useRef, useState } from "react";

import logoDark from "../../../../design-system/rlabs-studio/logos/rlabs-studio-horizontal-dark.svg";
import logoLight from "../../../../design-system/rlabs-studio/logos/rlabs-studio-horizontal-light.svg";
import { btn } from "@/features/ncr/flow-ui";
import { apiPost } from "@/lib/api/client";

const STAY_MS = 5000;
const FADE_MS = 400;
const PARTS = ["ball", "line", "name", "branches"] as const;

/** Studio's welcome, once per person (Figma page "Welcome animation"): the logo draws itself, then
 *  one line and Start, then Home, whose three lines have the same shape. Start, Esc, Enter or a
 *  click ends it at any time. With reduced motion it stands still and waits for Start. */
export function Welcome({ children }: { children: React.ReactNode }) {
  const [phase, setPhase] = useState<"on" | "leaving" | "gone">("on");
  const start = useRef<HTMLButtonElement>(null);
  const page = useRef<HTMLDivElement>(null);

  const finish = useCallback(() => setPhase((p) => (p === "on" ? "leaving" : p)), []);

  // Remembered as soon as it starts, so a reload never plays it again. If that fails, it only
  // means they see it once more.
  useEffect(() => {
    apiPost("/studio/welcome").catch(() => undefined);
  }, []);

  useEffect(() => {
    if (phase === "on") {
      start.current?.focus({ preventScroll: true });
      const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const timer = still ? 0 : window.setTimeout(finish, STAY_MS);
      const onKey = (e: KeyboardEvent) => {
        if (e.key === "Escape") finish();
      };
      window.addEventListener("keydown", onKey);
      return () => {
        window.clearTimeout(timer);
        window.removeEventListener("keydown", onKey);
      };
    }
    if (phase === "leaving") {
      const timer = window.setTimeout(() => setPhase("gone"), FADE_MS);
      return () => window.clearTimeout(timer);
    }
    page.current?.querySelector<HTMLElement>("input, a")?.focus({ preventScroll: true });
  }, [phase, finish]);

  return (
    <>
      <div ref={page} inert={phase === "on"} data-waiting={phase === "on" || undefined} className="st-behind">
        {children}
      </div>
      {phase !== "gone" && (
        <div role="dialog" aria-modal="true" aria-labelledby="welcome" className="st-welcome" data-leaving={phase === "leaving" || undefined} onClick={finish}>
          <h1 id="welcome" className="sr-only">
            Welcome to Rlabs Studio
          </h1>
          <div aria-hidden className="st-logo">
            {PARTS.map((part) => (
              <span key={part} data-part={part}>
                <Image src={logoDark} alt="" priority unoptimized className="hidden h-auto w-full dark:block" />
                <Image src={logoLight} alt="" priority unoptimized className="block h-auto w-full dark:hidden" />
              </span>
            ))}
          </div>
          <p className="st-welcome-text st-heading text-fg-secondary">See what your process really does.</p>
          <button ref={start} type="button" onClick={finish} className={`st-welcome-start ${btn.primary}`}>
            Start <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </button>
        </div>
      )}
    </>
  );
}
