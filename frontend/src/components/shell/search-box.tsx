"use client";

import { Search } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useRef } from "react";

/** Top-bar search: ⌘K (Ctrl K) focuses it; Enter searches the NCR list. Asking the MES joins
 *  with its slice. */
export function SearchBox() {
  const router = useRouter();
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        input.current?.focus();
        input.current?.select();
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <form
      role="search"
      onSubmit={(e) => {
        e.preventDefault();
        const q = input.current?.value.trim() ?? "";
        router.push(q ? `/ncrs?q=${encodeURIComponent(q)}` : "/ncrs");
      }}
      className="group flex h-[38px] w-full max-w-[460px] items-center gap-2.5 rounded-[9px] border border-subtle bg-sunken/80 px-3 duration-fast focus-within:border-accent-fg focus-within:bg-surface hover:border-default"
    >
      <Search aria-hidden size={16} strokeWidth={1.75} className="shrink-0 text-fg-muted" />
      <input
        ref={input}
        type="search"
        name="q"
        aria-label="Search NCRs"
        placeholder="Search NCRs, parts, customers"
        className="min-w-0 flex-1 bg-transparent type-body-sm text-fg-primary outline-none placeholder:text-fg-muted [&::-webkit-search-cancel-button]:hidden"
        style={{ boxShadow: "none" }}
      />
      <kbd className="kbd group-focus-within:hidden">⌘K</kbd>
    </form>
  );
}
