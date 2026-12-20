"use client";

import { useEffect } from "react";

/** Arriving at `#heading` (search result, TOC, glossary link): short accent wash on the target. */
export function HashWash() {
  useEffect(() => {
    const wash = () => {
      const id = decodeURIComponent(window.location.hash.slice(1));
      const el = id ? document.getElementById(id) : null;
      if (!el) return;
      if (el instanceof HTMLDetailsElement) el.open = true;
      el.setAttribute("data-docs-wash", "");
      setTimeout(() => el.removeAttribute("data-docs-wash"), 1200);
    };
    wash();
    window.addEventListener("hashchange", wash);
    return () => window.removeEventListener("hashchange", wash);
  }, []);
  return null;
}
