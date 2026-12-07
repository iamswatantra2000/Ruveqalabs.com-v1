"use client";

import { useEffect } from "react";

/** Floor tablet density (D13). Applies at ≤ 1024 px wide or with `?density=floor`
 *  (`?density=desk` forces the laptop layout). Floor = `data-density="floor"` +
 *  `data-theme="light"` on the docs root (Director decision: Figma D13 uses Signal Light, not
 *  the Floor theme). The inline script runs before first paint so a tablet never flashes the
 *  laptop layout; DensitySync keeps it right on resize and client navigation. */

export const DOCS_ROOT_ID = "docs-root";

function decide(): boolean {
  const param = new URLSearchParams(window.location.search).get("density");
  if (param === "floor") return true;
  if (param === "desk") return false;
  return window.matchMedia("(max-width: 1024px)").matches;
}

function apply(root: HTMLElement, floor: boolean) {
  if (floor) {
    root.setAttribute("data-density", "floor");
    root.setAttribute("data-theme", "light");
  } else {
    root.removeAttribute("data-density");
    root.removeAttribute("data-theme");
  }
}

/** Serialised into an inline <script> right after the root opens. Keep it dependency-free. */
export const DENSITY_SCRIPT = `(function(){try{var r=document.getElementById(${JSON.stringify(DOCS_ROOT_ID)});var p=new URLSearchParams(location.search).get("density");var f=p==="floor"?true:p==="desk"?false:matchMedia("(max-width: 1024px)").matches;if(f){r.setAttribute("data-density","floor");r.setAttribute("data-theme","light");}}catch(e){}})();`;

export function DensitySync({ search }: { search: string }) {
  useEffect(() => {
    const root = document.getElementById(DOCS_ROOT_ID);
    if (!root) return;
    const mq = window.matchMedia("(max-width: 1024px)");
    const sync = () => apply(root, decide());
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, [search]);
  return null;
}
