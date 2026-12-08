import { Check } from "lucide-react";

const STEPS = ["Upload", "Map", "Validate", "Done"] as const;

/** Upload → Map → Validate → Done. `current` is 0-based; earlier steps show as done. */
export function Stepper({ current }: { current: number }) {
  return (
    <ol aria-label="Import steps" className="flex items-center gap-3">
      {STEPS.map((label, i) => {
        const done = i < current || (i === current && i === STEPS.length - 1);
        const active = i === current;
        return (
          <li key={label} className="flex flex-1 items-center gap-3 last:flex-none" aria-current={active ? "step" : undefined}>
            <span
              className={`flex size-6 shrink-0 items-center justify-center rounded-full border type-caption font-semibold ${
                done
                  ? "border-success-border bg-success-solid text-fg-on-accent"
                  : active
                    ? "border-accent-fg bg-accent-bg text-fg-on-accent"
                    : "border-default text-fg-muted"
              }`}
            >
              {done ? <Check aria-hidden size={14} strokeWidth={2.5} /> : i + 1}
            </span>
            <span className={`type-body-sm whitespace-nowrap ${active ? "font-semibold text-fg-primary" : "text-fg-secondary"}`}>
              {label}
              {done && <span className="sr-only"> (done)</span>}
            </span>
            {i < STEPS.length - 1 && <span aria-hidden className={`h-px flex-1 ${i < current ? "bg-success-solid" : "bg-default"}`} />}
          </li>
        );
      })}
    </ol>
  );
}
