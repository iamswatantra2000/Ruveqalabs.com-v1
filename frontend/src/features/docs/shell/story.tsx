"use client";

import { usePathname } from "next/navigation";

/** The home page, All guides and the case have no left nav and a quieter top bar; guide pages keep both. */
const BROWSE = new Set(["/docs", "/docs/guides"]);
const isStory = (path: string) => BROWSE.has(path) || path === "/docs/case" || path.startsWith("/docs/case/");

export function GuidesOnly({ children }: { children: React.ReactNode }) {
  return isStory(usePathname()) ? null : children;
}

/** Home and All guides have their own large search field, so the top bar leaves its one out. */
export function UnlessBigSearch({ children }: { children: React.ReactNode }) {
  return BROWSE.has(usePathname()) ? null : children;
}

export function DocsMain({ children }: { children: React.ReactNode }) {
  const pad = isStory(usePathname()) ? "px-5 pt-6 sm:px-10" : "pt-docs-pad-top pl-docs-gap [[data-density=floor]_&]:px-8 [[data-density=floor]_&]:pt-8";
  return (
    <main id="main" className={`min-w-0 flex-1 pb-docs-pad-bottom ${pad}`}>
      {children}
    </main>
  );
}
