"use client";

import { FileSearch, Search, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";

import type { SearchRecord } from "@/features/docs/content/search-index";
import { rememberSearchHit, useProgress } from "@/features/docs/progress/store";
import { Keycap } from "@/features/docs/shell/parts";

import { didYouMean, search, type Group } from "./search-engine";

type IndexState = { status: "idle" | "loading" } | { status: "ready"; records: SearchRecord[] } | { status: "error" };

let indexPromise: Promise<SearchRecord[]> | null = null;
function loadIndex(): Promise<SearchRecord[]> {
  indexPromise ??= fetch("/docs/search-index.json").then((r) => {
    if (!r.ok) throw new Error(`search index ${r.status}`);
    return r.json() as Promise<SearchRecord[]>;
  });
  indexPromise.catch(() => {
    indexPromise = null;
  });
  return indexPromise;
}

const SUGGESTED = ["/docs/product/quick-start", "/docs/quality/8d-method", "/docs/product/glossary"];

type Option =
  | { kind: "hit"; id: string; href: string; title: string; snippet: string; planned?: boolean }
  | { kind: "ask"; id: string; query: string };

/** D09 ⌘K overlay (Figma 78:751): modal dialog, combobox input, grouped results with one
 *  active row (aria-activedescendant), keycap footer, "Ask the docs about '…'" as the last row.
 *  States: empty query (recent + suggested), loading (skeleton after 150 ms), results,
 *  no results (+ did you mean), unavailable (+ Try again). `forceState` is for `?state=`. */
export function SearchOverlay({
  open,
  initialQuery,
  forceState,
  onClose,
}: {
  open: boolean;
  initialQuery: string;
  forceState?: "loading" | "unavailable";
  onClose: () => void;
}) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const listId = useId();
  const [query, setQuery] = useState(initialQuery);
  const [active, setActive] = useState(0);
  const [index, setIndex] = useState<IndexState>({ status: "idle" });
  const [showSkeleton, setShowSkeleton] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const recentHrefs = useProgress().recent;

  // Open/close the native dialog (focus trap, inert page, Escape via the cancel event).
  useEffect(() => {
    const d = dialogRef.current;
    if (!d) return;
    if (open && !d.open) {
      d.showModal();
      inputRef.current?.focus();
    } else if (!open && d.open) d.close();
  }, [open]);

  useEffect(() => {
    if (!open || forceState) return;
    let cancelled = false;
    const t = setTimeout(() => !cancelled && setShowSkeleton(true), 150);
    loadIndex()
      .then((records) => !cancelled && setIndex({ status: "ready", records }))
      .catch(() => !cancelled && setIndex({ status: "error" }))
      .finally(() => clearTimeout(t));
    return () => {
      cancelled = true;
      clearTimeout(t);
    };
  }, [open, forceState, attempt]);

  const status = forceState === "loading" ? "loading" : forceState === "unavailable" ? "error" : index.status === "idle" ? "loading" : index.status;
  const records = useMemo(() => (index.status === "ready" ? index.records : []), [index]);
  const trimmed = query.trim();

  const groups: Group[] = useMemo(() => (status === "ready" && trimmed ? search(records, trimmed) : []), [status, records, trimmed]);
  const suggestion = useMemo(
    () => (status === "ready" && trimmed && groups.length === 0 ? didYouMean(records, trimmed) : undefined),
    [status, records, trimmed, groups.length],
  );
  const emptyGroups = useMemo(() => {
    if (status !== "ready" || trimmed) return [];
    const page = (href: string) => records.find((r) => r.kind === "page" && r.href === href);
    const recent = recentHrefs.map(page).filter((r): r is SearchRecord => Boolean(r));
    const suggested = SUGGESTED.map(page).filter((r): r is SearchRecord => Boolean(r) && !recentHrefs.includes(r!.href));
    const out: { label: string; hits: SearchRecord[] }[] = [];
    if (recent.length) out.push({ label: "Recent", hits: recent });
    out.push({ label: "Suggested", hits: suggested });
    return out;
  }, [status, trimmed, records, recentHrefs]);

  const options: Option[] = useMemo(() => {
    const list: Option[] = [];
    const src = trimmed ? groups.map((g) => ({ label: g.label, hits: g.hits.map((h) => ({ ...h, snippet: h.snippetView })) })) : emptyGroups;
    for (const g of src) for (const h of g.hits) list.push({ kind: "hit", id: `${listId}-${h.id}`, href: h.href, title: h.title, snippet: h.snippet, planned: h.planned });
    if (trimmed && status === "ready") list.push({ kind: "ask", id: `${listId}-ask`, query: trimmed });
    return list;
  }, [groups, emptyGroups, trimmed, status, listId]);

  // A new query starts from the first row (state adjusted during render, not in an effect).
  const [activeFor, setActiveFor] = useState(trimmed);
  if (activeFor !== trimmed) {
    setActiveFor(trimmed);
    setActive(0);
  }
  // No results: the Ask row is the only row and is highlighted (Figma 78:711).
  const activeIndex = Math.min(active, Math.max(0, options.length - 1));
  const activeOption = options[activeIndex];

  const close = useCallback(() => {
    onClose();
  }, [onClose]);

  const choose = useCallback(
    (opt: Option | undefined, newTab = false) => {
      if (!opt) return;
      const href = opt.kind === "hit" ? opt.href : `/docs/ask?q=${encodeURIComponent(opt.query)}`;
      if (opt.kind === "hit") rememberSearchHit(opt.href.split("#")[0] ?? opt.href);
      if (newTab) {
        window.open(href, "_blank", "noopener");
        return;
      }
      close();
      const [path, hash] = href.split("#");
      // Same page: a real hash change, so HashWash hears it and opens folded help.
      if (hash && path === window.location.pathname) window.location.hash = hash;
      else router.push(href);
    },
    [close, router],
  );

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActive((i) => Math.min(options.length - 1, i + 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActive((i) => Math.max(0, i - 1));
    } else if (e.key === "Enter") {
      e.preventDefault();
      choose(activeOption, e.metaKey || e.ctrlKey);
    }
  };

  let optionCursor = 0;
  const row = (opt: Option) => {
    const i = optionCursor++;
    const on = i === activeIndex;
    if (opt.kind === "ask") {
      return (
        <li
          key={opt.id}
          id={opt.id}
          role="option"
          aria-selected={on}
          onMouseMove={() => setActive(i)}
          onClick={() => choose(opt)}
          className={`flex cursor-pointer items-center gap-3 rounded-button border p-3 ${on ? "border-ai-border bg-ai-bg" : "border-transparent"}`}
        >
          <Sparkles aria-hidden size={16} strokeWidth={1.5} className="shrink-0 text-ai-fg" />
          <span className="flex-1 truncate type-docs-small text-ai-fg">Ask the docs about “{opt.query}”</span>
          <span className="rounded-full border border-ai-border px-2 py-px type-label text-ai-fg">AI</span>
          {on ? <Keycap className="bg-sunken py-px">↵</Keycap> : null}
        </li>
      );
    }
    return (
      <li
        key={opt.id}
        id={opt.id}
        role="option"
        aria-selected={on}
        onMouseMove={() => setActive(i)}
        onClick={(e) => choose(opt, e.metaKey || e.ctrlKey)}
        className={`flex cursor-pointer items-center gap-3 rounded-button border p-3 ${on ? "border-default bg-surface" : "border-transparent"}`}
      >
        <FileSearch aria-hidden size={16} strokeWidth={1.5} className={`shrink-0 ${on ? "text-accent-fg" : "text-fg-muted"}`} />
        <span className="flex min-w-0 flex-1 flex-col gap-0.5">
          <span className="flex items-center gap-2 type-docs-small text-fg-primary">
            <span className="truncate">{opt.title}</span>
            {opt.planned ? <span className="rounded-full border border-default px-2 type-docs-caption text-fg-secondary">Planned</span> : null}
          </span>
          <span className="truncate type-docs-caption text-fg-muted">{opt.snippet}</span>
        </span>
        {on ? <Keycap className="bg-sunken py-px">↵</Keycap> : null}
      </li>
    );
  };

  const groupLabel = (label: string) => (
    <li role="presentation" key={`label-${label}`} className="px-4 pt-2 pb-1 type-label text-fg-muted">
      {label}
    </li>
  );

  return (
    <dialog
      ref={dialogRef}
      aria-label="Search the docs"
      onCancel={(e) => {
        // First Esc clears the query, second closes (APG combobox).
        e.preventDefault();
        if (query) setQuery("");
        else close();
      }}
      onClick={(e) => {
        if (e.target === dialogRef.current) close();
      }}
      onClose={close}
      className="fixed top-[120px] m-0 mx-auto w-docs-search max-w-[calc(100vw-32px)] overflow-hidden rounded-overlay border border-default bg-raised p-0 text-fg-primary shadow-overlay transition-[opacity,scale,translate] duration-base ease-docs-out backdrop:bg-overlay-scrim starting:-translate-y-2 starting:scale-[0.96] starting:opacity-0 motion-reduce:starting:translate-y-0 motion-reduce:starting:scale-100"
    >
      <div className="flex items-center gap-3 border-b border-subtle p-4">
        <Search aria-hidden size={20} strokeWidth={1.5} className="shrink-0 text-fg-secondary" />
        <input
          ref={inputRef}
          type="text"
          role="combobox"
          aria-label="Search the docs"
          aria-expanded={options.length > 0}
          aria-controls={listId}
          aria-autocomplete="list"
          aria-activedescendant={activeOption?.id}
          autoComplete="off"
          spellCheck={false}
          placeholder="Search the docs"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={onKeyDown}
          className="min-w-0 flex-1 bg-transparent type-docs-body text-fg-primary outline-none placeholder:text-fg-muted focus-visible:shadow-none focus-visible:outline-none"
        />
        <button type="button" onClick={close} aria-label="Esc, close search" className="rounded-input">
          <Keycap className="bg-sunken py-px">esc</Keycap>
        </button>
      </div>

      {/* tabIndex: the results scroll once there are many, so keyboard users must be able to
          reach and scroll the region (axe scrollable-region-focusable). */}
      <div tabIndex={0} aria-label="Search results" className="max-h-[min(60dvh,520px)] overflow-y-auto rounded-card p-2">
        {status === "loading" ? (
          showSkeleton || forceState ? (
            <ul aria-label="Loading results" className="flex flex-col gap-2 p-2">
              {[0, 1, 2].map((i) => (
                <li key={i} className="flex items-center gap-3 rounded-button p-3">
                  <span className="size-4 rounded-input bg-sunken motion-safe:animate-pulse" />
                  <span className="flex flex-1 flex-col gap-2">
                    <span className="h-3.5 w-3/5 rounded-input bg-sunken motion-safe:animate-pulse" />
                    <span className="h-3 w-4/5 rounded-input bg-sunken motion-safe:animate-pulse" />
                  </span>
                </li>
              ))}
            </ul>
          ) : null
        ) : status === "error" ? (
          <div className="flex flex-col items-center gap-2 px-6 py-8 text-center">
            <Search aria-hidden size={24} strokeWidth={1.5} className="text-fg-muted" />
            <p className="type-docs-h4 text-fg-primary">Search isn&apos;t working right now</p>
            <p className="type-docs-small text-fg-muted">Try again in a moment. You can still browse from Docs home.</p>
            <button
              type="button"
              onClick={() => {
                setIndex({ status: "loading" });
                setAttempt((a) => a + 1);
              }}
              className="mt-2 h-control-lg rounded-button border border-strong bg-raised px-5 type-docs-button text-fg-primary hover:bg-surface"
            >
              Try again
            </button>
          </div>
        ) : (
          <>
            {trimmed && groups.length === 0 ? (
              <div className="flex flex-col items-center gap-2 px-6 py-8 text-center" role="status">
                <Search aria-hidden size={24} strokeWidth={1.5} className="text-fg-muted" />
                <p className="type-docs-h4 text-fg-primary">No results for “{trimmed}”</p>
                {suggestion ? (
                  <p className="type-docs-small text-fg-muted">
                    Did you mean{" "}
                    <button type="button" className="font-semibold text-accent-fg underline-offset-2 hover:underline" onClick={() => setQuery(suggestion)}>
                      {suggestion}
                    </button>
                    ?
                  </p>
                ) : (
                  <p className="type-docs-small text-fg-muted">Try a shorter word, or check the glossary.</p>
                )}
              </div>
            ) : null}
            <ul id={listId} role="listbox" aria-label="Results" className="flex flex-col gap-0.5">
              {(trimmed ? groups.map((g) => ({ label: g.label, opts: options.filter((o) => o.kind === "hit" && g.hits.some((h) => `${listId}-${h.id}` === o.id)) })) : emptyGroups.map((g) => ({ label: g.label, opts: options.filter((o) => o.kind === "hit" && g.hits.some((h) => `${listId}-${h.id}` === o.id)) }))).flatMap((g) => [groupLabel(g.label), ...g.opts.map(row)])}
              {options.filter((o) => o.kind === "ask").map(row)}
            </ul>
            <p className="sr-only" role="status">
              {trimmed ? `${options.length - 1} results` : ""}
            </p>
          </>
        )}
      </div>

      <div className="flex items-center gap-4 border-t border-subtle bg-surface px-4 py-3 type-docs-caption text-fg-muted">
        <span className="flex items-center gap-2">
          <Keycap className="bg-sunken py-px">↑↓</Keycap> to move
        </span>
        <span className="flex items-center gap-2">
          <Keycap className="bg-sunken py-px">↵</Keycap> to open
        </span>
        <span className="flex items-center gap-2">
          <Keycap className="bg-sunken py-px">esc</Keycap> to close
        </span>
      </div>
    </dialog>
  );
}
