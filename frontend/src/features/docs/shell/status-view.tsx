"use client";

import { FileSearch, FileX, Search, WifiOff } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

import { useDocsSearch } from "@/features/docs/search/search-provider";

import { Keycap } from "./parts";

export type StatusKind = "not-found" | "offline" | "render-error";

const COPY: Record<StatusKind, { Icon: typeof FileSearch; title: string; body: string }> = {
  "not-found": {
    Icon: FileSearch,
    title: "We can't find that page",
    body: "The link may be mistyped, or the page moved when the docs were reorganised. Search for what you need, or start from Docs home or Learn.",
  },
  offline: {
    Icon: WifiOff,
    title: "You're offline",
    body: "This page needs a connection. Pages you've opened before may still work. Try again when you're back online.",
  },
  "render-error": {
    Icon: FileX,
    title: "This page didn't load",
    body: "Something went wrong on our side while showing this page. Try again, or start from Docs home or Learn.",
  },
};

const PRIMARY =
  "flex h-control-lg items-center justify-center rounded-button bg-accent-bg px-5 type-docs-button text-fg-on-accent transition-colors duration-fast hover:bg-accent-hover";
const SECONDARY =
  "flex h-control-lg items-center justify-center rounded-button border border-strong bg-raised px-5 type-docs-button text-fg-primary transition-colors duration-fast hover:bg-surface";

/** "/docs/learn/genealogy-and-tracability" → "genealogy tracability" (the words worth searching). */
export function slugWords(path: string): string {
  const last = path.split("/").filter(Boolean).pop() ?? "";
  return last
    .split("-")
    .filter((w) => w.length > 2 && !["and", "the", "docs"].includes(w))
    .join(" ");
}

/** D14 (Figma 91:681 404 · 91:870 offline · 91:1016 failed): never strand the reader. Full shell
 *  stays; message, a search field pre-filled from the URL (404), and ways home. */
/** D14 404 view; reads the requested path itself so the route's not-found.tsx can stay a
 *  server component. */
export function DocsNotFoundView() {
  return <DocsStatusView kind="not-found" path={usePathname()} />;
}

export function DocsStatusView({ kind, path, onRetry }: { kind: StatusKind; path: string; onRetry?: () => void }) {
  const { openSearch } = useDocsSearch();
  const [query, setQuery] = useState(kind === "not-found" ? slugWords(path) : "");
  const c = COPY[kind];
  return (
    <div className="flex max-w-[560px] flex-col items-start gap-6 pt-28 [[data-density=floor]_&]:pt-12">
      <span className="flex size-12 items-center justify-center rounded-card border border-default bg-surface text-fg-primary">
        <c.Icon aria-hidden size={20} strokeWidth={1.5} />
      </span>
      <div className="flex flex-col gap-4">
        {kind === "not-found" ? (
          <p className="type-docs-code text-fg-muted">
            404 · <span className="break-all">{path}</span>
          </p>
        ) : null}
        <h1 className="type-docs-h1 text-fg-primary">{c.title}</h1>
        <p className="type-docs-lead text-fg-secondary">{c.body}</p>
      </div>
      {kind === "not-found" ? (
        <form
          role="search"
          className="flex h-control-lg w-full items-center gap-3 rounded-button border border-default bg-surface px-4"
          onSubmit={(e) => {
            e.preventDefault();
            openSearch(query);
          }}
        >
          <Search aria-hidden size={16} strokeWidth={1.5} className="text-fg-muted" />
          <label htmlFor="nf-search" className="sr-only">
            Search the docs
          </label>
          <input
            id="nf-search"
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="min-w-0 flex-1 bg-transparent type-docs-body text-fg-primary outline-none"
          />
          <Keycap className="bg-sunken py-px">Enter</Keycap>
        </form>
      ) : null}
      <div className="flex flex-wrap gap-3">
        {onRetry ? (
          <button type="button" onClick={onRetry} className={PRIMARY}>
            Try again
          </button>
        ) : null}
        <Link href="/docs" className={onRetry ? SECONDARY : PRIMARY}>
          Go to Docs home
        </Link>
        <Link href="/docs/learn" className={SECONDARY}>
          Learn quality and MES
        </Link>
      </div>
      <p className="type-docs-caption text-fg-muted">
        {kind === "render-error"
          ? "If it keeps happening, tell us with the feedback at the bottom of any page."
          : "Did a link in the docs bring you here? Tell us at the bottom of any page and we'll fix it."}
      </p>
    </div>
  );
}
