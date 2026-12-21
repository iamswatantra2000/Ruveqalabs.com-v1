"use client";

import Image from "next/image";
import { useCallback, useEffect, useRef, useState } from "react";

import introDark from "../../../public/brand/logo-intro-dark.svg";
import introLight from "../../../public/brand/logo-intro-light.svg";

const PLAY_MS = 3300; // the 3 s intro plus a short hold on the finished logo
const FADE_MS = 300;
const MAX_WAIT_MS = 6000; // never hold the page longer than this, even on a slow connection

/** Signal's one logo motion: the mark stretches into the full logo and the name is revealed.
 *  Shown once per tab session (html[data-intro="play"], set before paint); click, Esc or Skip cuts it. */
export function LogoIntro() {
  const [leaving, setLeaving] = useState(false);
  const [gone, setGone] = useState(false);
  const stage = useRef<HTMLDivElement>(null);

  const finish = useCallback(() => {
    const root = window.document.documentElement;
    if (root.dataset.intro !== "play") return;
    root.dataset.intro = "done"; // the page rises in while the overlay fades
    setLeaving(true);
    window.setTimeout(() => setGone(true), FADE_MS);
  }, []);

  useEffect(() => {
    if (window.document.documentElement.dataset.intro !== "play") return;
    // The SVG's own clock starts when it loads, so time the hand-over from then, not from mount.
    const img = [...(stage.current?.querySelectorAll("img") ?? [])].find((i) => i.offsetParent);
    let timer = 0;
    const start = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(finish, PLAY_MS);
    };
    if (!img || img.complete) start();
    else {
      img.addEventListener("load", start, { once: true });
      timer = window.setTimeout(finish, MAX_WAIT_MS);
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape" || e.key === "Enter" || e.key === " ") finish();
    };
    window.addEventListener("keydown", onKey);
    return () => {
      window.clearTimeout(timer);
      img?.removeEventListener("load", start);
      window.removeEventListener("keydown", onKey);
    };
  }, [finish]);

  if (gone) return null;
  const size = { width: 676, height: 150 };
  return (
    <div
      className="rq-intro fixed inset-0 z-50 flex-col items-center justify-center gap-10 bg-canvas px-6"
      data-leaving={leaving || undefined}
      onClick={finish}
    >
      <div ref={stage} className="w-full max-w-[520px]">
        <Image src={introDark} alt="Ruveqalabs" {...size} priority unoptimized className="hidden h-auto w-full dark:block" />
        <Image src={introLight} alt="Ruveqalabs" {...size} priority unoptimized className="block h-auto w-full dark:hidden" />
      </div>
      <button
        type="button"
        onClick={finish}
        className="rq-intro-skip absolute bottom-8 h-control-md rounded-button px-3.5 type-caption text-fg-muted duration-fast hover:bg-sunken hover:text-fg-primary"
      >
        Skip intro
      </button>
    </div>
  );
}
