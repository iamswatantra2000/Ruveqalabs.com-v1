"use client";

import { useId, useRef, type KeyboardEvent, type ReactNode } from "react";

import { useRole } from "./progress-bridge";
import { useHydrated } from "./use-hydrated";

/** APG tabs with automatic activation: ←/→ move and select, Home/End jump, one tab stop.
 *  The chosen role is remembered (progress interface) and shared by every RoleTabs on the site.
 *  Without JS: every role as a heading with its section, so nothing is hidden. */
export function RoleTabsClient({ roles }: { roles: { name: string; body: ReactNode }[] }) {
  const hydrated = useHydrated();
  const [saved, setRole] = useRole();
  const base = useId();
  const tabRefs = useRef<(HTMLButtonElement | null)[]>([]);

  if (!hydrated) {
    return (
      <div className="flex max-w-docs-content flex-col gap-6">
        {roles.map((r) => (
          <section key={r.name} className="flex flex-col gap-2 border-t border-subtle pt-4">
            <h3 className="!m-0 type-docs-small-strong text-fg-primary">For the {r.name.toLowerCase()}</h3>
            <div className="type-docs-body text-fg-secondary [&>*+*]:mt-3">{r.body}</div>
          </section>
        ))}
      </div>
    );
  }

  const index = Math.max(0, roles.findIndex((r) => r.name === saved));
  const select = (i: number) => {
    const r = roles[i];
    if (!r) return;
    setRole(r.name);
    tabRefs.current[i]?.focus();
  };
  const onKeyDown = (e: KeyboardEvent) => {
    const last = roles.length - 1;
    const next =
      e.key === "ArrowRight" ? (index === last ? 0 : index + 1)
      : e.key === "ArrowLeft" ? (index === 0 ? last : index - 1)
      : e.key === "Home" ? 0
      : e.key === "End" ? last
      : null;
    if (next === null) return;
    e.preventDefault();
    select(next);
  };

  return (
    <div className="flex max-w-docs-content flex-col gap-4">
      <div role="tablist" aria-label="Show this page for" className="flex flex-wrap border-b border-subtle" onKeyDown={onKeyDown}>
        {roles.map((r, i) => {
          const selected = i === index;
          return (
            <button
              key={r.name}
              ref={(el) => {
                tabRefs.current[i] = el;
              }}
              id={`${base}-tab-${i}`}
              role="tab"
              type="button"
              aria-selected={selected}
              aria-controls={`${base}-panel-${i}`}
              tabIndex={selected ? 0 : -1}
              onClick={() => select(i)}
              className={`relative -mb-px min-h-11 rounded-t-input p-3 type-docs-small transition-colors duration-fast [[data-density=floor]_&]:min-h-docs-target ${
                selected ? "text-fg-primary" : "text-fg-muted hover:text-fg-primary"
              }`}
            >
              {r.name}
              <span
                aria-hidden
                className={`absolute inset-x-0 bottom-0 h-0.5 origin-center bg-accent-bg transition-transform duration-base ease-docs-out ${
                  selected ? "scale-x-100" : "scale-x-0"
                }`}
              />
            </button>
          );
        })}
      </div>
      {roles.map((r, i) => (
        <div
          key={r.name}
          id={`${base}-panel-${i}`}
          role="tabpanel"
          aria-labelledby={`${base}-tab-${i}`}
          hidden={i !== index}
          tabIndex={0}
          className="rounded-input type-docs-body text-fg-secondary [&>*+*]:mt-3"
        >
          {r.body}
        </div>
      ))}
    </div>
  );
}
