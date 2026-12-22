"use client";

import { Search } from "lucide-react";

import { useDocsSearch } from "./search-provider";

/** The large search field on the docs home and All guides. Opens the same overlay as ⌘K,
 *  which also offers "Ask the docs" for the words typed. */
export function BigSearch() {
  const { openSearch } = useDocsSearch();
  return (
    <button
      type="button"
      onClick={() => openSearch()}
      className="flex h-14 w-full max-w-[640px] items-center gap-3 rounded-xl border border-control px-5 text-left type-docs-body text-fg-muted transition-colors duration-fast hover:border-accent-bg"
    >
      <Search aria-hidden size={18} strokeWidth={1.5} />
      Search or ask a question
    </button>
  );
}
