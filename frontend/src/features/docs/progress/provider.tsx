"use client";

import { usePathname, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { presetData } from "./presets";
import { markVisited, ProgressPresetContext, recordDepth, setPresetSink } from "./store";
import type { ProgressData } from "./types";

/** Applies a `?state=` progress preset (first-visit, all-done, storage-blocked …) to everything
 *  under the docs layout, nav included. Writes made while a preset shows stay in memory. */
export function ProgressPresetProvider({ children }: { children: React.ReactNode }) {
  const state = useSearchParams().get("state");
  const preset = useMemo(() => presetData(state), [state]);
  const [edited, setEdited] = useState<{ state: string | null; data: ProgressData } | null>(null);
  const data = edited && edited.state === state ? edited.data : preset?.data;

  useEffect(() => {
    if (!preset) return;
    setPresetSink((fn) => setEdited((cur) => ({ state, data: fn(cur && cur.state === state ? cur.data : preset.data) })));
    return () => setPresetSink(null);
  }, [preset, state]);

  const value = useMemo(() => (preset && data ? { data, blocked: preset.blocked } : null), [preset, data]);
  return <ProgressPresetContext value={value}>{children}</ProgressPresetContext>;
}

/** Marks the current docs page visited and records how far down it was read
 *  (drives "In progress" and the bar on D02). Renders nothing. */
export function ReadingTracker({ href }: { href: string }) {
  const pathname = usePathname();
  useEffect(() => {
    if (pathname !== href) return;
    markVisited(href);
    let frame = 0;
    const onScroll = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        if (max > 0) recordDepth(href, window.scrollY / max);
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", onScroll);
    };
  }, [href, pathname]);
  return null;
}
