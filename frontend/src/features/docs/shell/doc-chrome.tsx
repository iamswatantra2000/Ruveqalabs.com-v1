"use client";

import { useEffect, type ComponentProps } from "react";

import { useLessonStatus } from "@/features/docs/progress/store";

import { PageHeader } from "./parts";

/** Page header whose "Done" pill follows the reader's progress (or `?state=completed`). */
export function DocHeader({ href, forceCompleted, ...props }: Omit<ComponentProps<typeof PageHeader>, "completed"> & { href: string; forceCompleted?: boolean }) {
  const status = useLessonStatus(href);
  return <PageHeader {...props} completed={forceCompleted || status === "done"} />;
}

/** Arriving at `#heading` (search result, TOC, glossary link): short accent wash on the target. */
export function HashWash() {
  useEffect(() => {
    const wash = () => {
      const id = decodeURIComponent(window.location.hash.slice(1));
      const el = id ? document.getElementById(id) : null;
      if (!el) return;
      el.setAttribute("data-docs-wash", "");
      setTimeout(() => el.removeAttribute("data-docs-wash"), 1200);
    };
    wash();
    window.addEventListener("hashchange", wash);
    return () => window.removeEventListener("hashchange", wash);
  }, []);
  return null;
}
