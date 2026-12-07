/** Docs/Progress bar (Figma 68:260): 6 px track in border-subtle, accent fill (success when
 *  `tone="success"`). The fill is scaleX, never width (motion-spec rule 2), and eases over
 *  duration-slow; reduced motion keeps only opacity transitions (Signal base), so it jumps.
 *  Always pair it with a text count; the bar alone never carries the meaning. */
export function ProgressBar({
  value,
  label,
  tone = "accent",
  className = "w-60",
}: {
  /** 0–100 */
  value: number;
  /** Accessible name, e.g. "Quick start progress". */
  label: string;
  tone?: "accent" | "success";
  className?: string;
}) {
  const v = Math.max(0, Math.min(100, value));
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(v)}
      className={`relative h-1.5 shrink-0 overflow-hidden rounded-full bg-subtle ${className}`}
    >
      <div
        className={`absolute inset-0 origin-left rounded-full transition-[transform,background-color] duration-slow ease-docs-out ${
          tone === "success" ? "bg-success-solid" : "bg-accent-bg"
        }`}
        style={{ transform: `scaleX(${v / 100})` }}
      />
    </div>
  );
}
