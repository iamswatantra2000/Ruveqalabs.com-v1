import { BadgeCheck, Check, Flag, PenLine, Search } from "lucide-react";

const LATER = [
  ["Write 8D", PenLine],
  ["Approve", BadgeCheck],
  ["Act and close", Flag],
] as const;
const DOT = "flex size-11 shrink-0 items-center justify-center rounded-full";

/** Drawn, not a screenshot: the top of an NCR at Find cause (features/ncr/step-page.tsx), with the
 *  demo case. If that page's sentence, button or steps change, change them here. */
export function NcrPicture() {
  return (
    <div
      role="img"
      aria-label="The top of an NCR, Crack on BRK-220. The large sentence says: Why did these parts fail? Compare them with good ones. The button beside it is Rank the causes. Below are five steps: Contain is done, Find cause is open, and Write 8D, Approve, and Act and close come later."
      className="flex flex-col gap-7 rounded-2xl border border-subtle p-5 sm:p-8"
    >
      <div className="flex flex-wrap items-end justify-between gap-5">
        <span className="flex flex-col gap-1">
          <span className="pb-1 type-docs-caption text-fg-secondary">Crack on BRK-220 · OEM-A · CC-2026-118</span>
          <span className="type-docs-h2 text-fg-primary">Why did these parts fail?</span>
          <span className="type-docs-h2 text-fg-muted">Compare them with good ones.</span>
        </span>
        <span className="flex h-11 items-center rounded-full bg-accent-bg px-5 type-docs-button text-fg-on-accent">Rank the causes</span>
      </div>
      <div className="flex flex-wrap items-center gap-2 self-start rounded-full border border-subtle p-1.5">
        <span className={`${DOT} bg-success-bg text-success-fg`}>
          <Check size={18} strokeWidth={2.5} />
        </span>
        <span className="flex items-center gap-1 rounded-full bg-accent-subtle pr-5 text-accent-fg">
          <span className={DOT}>
            <Search size={18} strokeWidth={1.75} />
          </span>
          <span className="flex flex-col">
            <span className="type-docs-small-strong text-fg-primary">Find cause</span>
            <span className="type-docs-caption">Compare with good parts</span>
          </span>
        </span>
        {LATER.map(([label, Icon]) => (
          <span key={label} className={`${DOT} text-fg-muted`}>
            <Icon size={18} strokeWidth={1.75} />
          </span>
        ))}
      </div>
    </div>
  );
}
