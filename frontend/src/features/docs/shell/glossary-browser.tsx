"use client";

import { Hash, Info, Search, X } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState, useSyncExternalStore, type ReactNode } from "react";

import { useDocsSearch } from "@/features/docs/search/search-provider";

import { Toast } from "./parts";

export type GlossaryItem = { id: string; term: string; letter: string; text: string; node: ReactNode };

const LETTERS = ["#", ..."ABCDEFGHIJKLMNOPQRSTUVWXYZ"];
const TOAST_EVENT = "docs:link-copied";

/** "#" next to an entry heading: copies the entry's link and shows the "Link copied" toast. */
export function CopyLinkButton({ id, term }: { id: string; term: string }) {
  return (
    <button
      type="button"
      aria-label={`Copy link to ${term}`}
      onClick={async () => {
        const url = `${window.location.origin}${window.location.pathname}#${id}`;
        try {
          await navigator.clipboard.writeText(url);
        } catch {
          // Clipboard refused (permissions / insecure context): the hash still changes below.
        }
        history.replaceState(null, "", `#${id}`);
        window.dispatchEvent(new CustomEvent(TOAST_EVENT));
      }}
      className="flex size-6 items-center justify-center rounded-input text-fg-muted transition-colors duration-fast hover:text-fg-primary"
    >
      <Hash aria-hidden size={16} strokeWidth={1.5} />
    </button>
  );
}

function subscribeHash(cb: () => void) {
  window.addEventListener("hashchange", cb);
  return () => window.removeEventListener("hashchange", cb);
}

function readHash(): string {
  try {
    return decodeURIComponent(window.location.hash.slice(1));
  } catch {
    return "";
  }
}

/** D08 glossary list (Figma 83:1764): filter field, A–Z index (letters without matches are
 *  disabled), letter groups, entries. States: filtered (count announced), no match, link copied
 *  toast, missing anchor note. `?q=` pre-fills the filter; `?state=link-copied` shows the toast. */
export function GlossaryBrowser({ items }: { items: GlossaryItem[] }) {
  const params = useSearchParams();
  const { openSearch } = useDocsSearch();
  const [query, setQuery] = useState(params.get("q") ?? "");
  const [toast, setToast] = useState(params.get("state") === "link-copied");
  const hash = useSyncExternalStore(subscribeHash, readHash, () => "");
  const missing = hash && !items.some((i) => i.id === hash) ? hash : null;

  useEffect(() => {
    const show = () => setToast(true);
    window.addEventListener(TOAST_EVENT, show);
    return () => window.removeEventListener(TOAST_EVENT, show);
  }, []);

  const q = query.trim().toLowerCase();
  const visible = useMemo(() => (q ? items.filter((i) => i.term.toLowerCase().includes(q) || i.text.toLowerCase().includes(q)) : items), [items, q]);
  const letters = new Set(visible.map((i) => i.letter));

  return (
    <div className="flex flex-col gap-8 [&_h2]:m-0 [&_h3]:m-0 [&_li+li]:mt-0 [&_ul]:list-none [&_ul]:p-0">
      {missing ? (
        <p className="flex items-center gap-3 rounded-card border border-default bg-surface px-4 py-3 type-docs-small text-fg-secondary">
          <Info aria-hidden size={16} strokeWidth={1.5} className="text-fg-muted" />
          That term isn&apos;t in the glossary yet.
        </p>
      ) : null}

      <div className="sticky top-docs-topbar z-10 -mx-2 flex flex-col gap-3 border-b border-subtle bg-canvas px-2 pt-3 pb-4">
        <div className="flex h-control-lg items-center gap-2 rounded-button border border-control bg-canvas px-3 focus-within:border-accent-bg">
          <Search aria-hidden size={16} strokeWidth={1.5} className="text-fg-muted" />
          <input
            type="search"
            aria-label="Filter terms"
            placeholder={`Filter ${items.length} terms`}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="min-w-0 flex-1 bg-transparent type-docs-small text-fg-primary outline-none placeholder:text-fg-muted [&::-webkit-search-cancel-button]:hidden"
          />
          {query ? (
            <button type="button" aria-label="Clear filter" onClick={() => setQuery("")} className="rounded-input p-1 text-fg-muted hover:text-fg-primary">
              <X aria-hidden size={16} strokeWidth={1.5} />
            </button>
          ) : null}
        </div>
        <nav aria-label="Glossary index">
          <ul className="flex items-center justify-between">
            {LETTERS.map((l) => {
              const on = letters.has(l);
              return (
                <li key={l}>
                  {on ? (
                    <a
                      href={`#letter-${l === "#" ? "num" : l}`}
                      className="flex size-6.5 items-center justify-center rounded-input type-docs-small-strong text-fg-primary transition-colors duration-fast hover:bg-raised"
                    >
                      {l}
                    </a>
                  ) : (
                    <span aria-disabled="true" className="flex size-6.5 items-center justify-center type-docs-small text-fg-muted opacity-50">
                      {l}
                    </span>
                  )}
                </li>
              );
            })}
          </ul>
        </nav>
        <p role="status" aria-live="polite" className={q ? "type-docs-caption text-fg-muted" : "sr-only"}>
          {q ? `Showing ${visible.length} ${visible.length === 1 ? "term" : "terms"}` : ""}
        </p>
      </div>

      {visible.length === 0 ? (
        <div className="flex flex-col items-start gap-3 py-6">
          <p className="type-docs-h4 text-fg-primary">No terms match “{query.trim()}”.</p>
          <p className="flex items-center gap-3 type-docs-small">
            <button type="button" onClick={() => setQuery("")} className="font-semibold text-accent-fg hover:underline">
              Clear filter
            </button>
            <span aria-hidden className="text-fg-muted">
              ·
            </span>
            <button type="button" onClick={() => openSearch(query.trim())} className="font-semibold text-accent-fg hover:underline">
              Search all docs (⌘K)
            </button>
          </p>
        </div>
      ) : (
        LETTERS.filter((l) => letters.has(l)).map((l) => (
          <section key={l} aria-labelledby={`letter-${l === "#" ? "num" : l}`} className="flex flex-col gap-10">
            <h2 id={`letter-${l === "#" ? "num" : l}`} className="scroll-mt-[calc(var(--docs-topbar-h)+140px)] type-docs-h2 text-fg-muted">
              {l}
            </h2>
            {visible
              .filter((i) => i.letter === l)
              .map((i) => (
                <div key={i.id}>{i.node}</div>
              ))}
          </section>
        ))
      )}

      {toast ? <Toast kind="link-copied" onDone={() => setToast(false)} /> : null}
    </div>
  );
}
