"use client";

import { Search } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";

import { Keycap } from "@/features/docs/shell/parts";

import { SearchOverlay } from "./search-overlay";

type Ctx = { openSearch: (query?: string) => void };
const SearchContext = createContext<Ctx>({ openSearch: () => {} });
export const useDocsSearch = () => useContext(SearchContext);

function isTyping(target: EventTarget | null): boolean {
  const el = target as HTMLElement | null;
  return Boolean(el && (el.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(el.tagName)));
}

/** Owns the ⌘K overlay for the whole docs shell: ⌘K / Ctrl K anywhere, "/" when not typing.
 *  `?search=open&q=…&state=loading|unavailable` opens it for review. Focus goes back to
 *  whatever opened it. */
export function SearchProvider({ children }: { children: React.ReactNode }) {
  const params = useSearchParams();
  const fromUrl = params.get("search") === "open";
  const urlState = params.get("state");
  const forceState = fromUrl && (urlState === "loading" || urlState === "unavailable") ? urlState : undefined;
  const [open, setOpen] = useState(fromUrl);
  const [initial, setInitial] = useState(fromUrl ? (params.get("q") ?? "") : "");
  const [session, setSession] = useState(0);
  const returnFocus = useRef<HTMLElement | null>(null);

  const openSearch = useCallback((query = "") => {
    returnFocus.current = document.activeElement as HTMLElement | null;
    setInitial(query);
    setSession((s) => s + 1);
    setOpen(true);
  }, []);

  const close = useCallback(() => {
    setOpen(false);
    returnFocus.current?.focus?.();
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openSearch();
      } else if (e.key === "/" && !isTyping(e.target) && !e.metaKey && !e.ctrlKey && !e.altKey) {
        e.preventDefault();
        openSearch();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [openSearch]);

  return (
    <SearchContext value={{ openSearch }}>
      {children}
      <SearchOverlay key={session} open={open} initialQuery={initial} forceState={forceState} onClose={close} />
    </SearchContext>
  );
}

/** Top-bar search field (Figma 67:1725): a button that looks like a field. Floor: icon + label. */
export function SearchTrigger() {
  const { openSearch } = useDocsSearch();
  return (
    <button
      type="button"
      onClick={() => openSearch()}
      aria-keyshortcuts="Meta+K Control+K /"
      className="flex h-control-md w-80 items-center gap-2 rounded-button border border-control bg-sunken pr-2 pl-3 text-left transition-colors duration-fast hover:border-strong [[data-density=floor]_&]:h-control-floor [[data-density=floor]_&]:w-auto [[data-density=floor]_&]:px-4"
    >
      <Search aria-hidden size={16} strokeWidth={1.5} className="text-fg-muted [[data-density=floor]_&]:size-5" />
      <span className="flex-1 type-docs-small text-fg-muted [[data-density=floor]_&]:type-docs-floor-body">Search the docs</span>
      <span className="[[data-density=floor]_&]:hidden">
        <Keycap className="bg-raised py-0.5">⌘K</Keycap>
      </span>
    </button>
  );
}
