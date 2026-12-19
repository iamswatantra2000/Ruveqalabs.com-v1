/** The 5-Why of D4 as the reader sees it. No hooks: the report page renders it. */
import type { Section, Why } from "@/lib/api/types";

export const WHY_PARTS: [Why["part"], string][] = [
  ["occurrence", "Why it happened"],
  ["escape", "Why it wasn't caught"],
];

export function WhyList({ section }: { section: Section }) {
  return WHY_PARTS.map(([part, head]) => {
    const rows = (section.whys ?? []).filter((w) => w.part === part);
    if (!rows.length) return null;
    return (
      <div key={part} className="flex max-w-[72ch] flex-col gap-3">
        <h3 className="type-label text-fg-muted">5-Why: {head.toLowerCase()}</h3>
        <ol className="flex flex-col gap-3 border-l-2 border-subtle pl-4">
          {rows.map((w, i) => (
            <li key={i} className="flex flex-col gap-0.5 type-body-sm">
              <span className="text-fg-secondary">{w.why}</span>
              <span className="text-fg-primary">{w.because}</span>
            </li>
          ))}
        </ol>
      </div>
    );
  });
}
