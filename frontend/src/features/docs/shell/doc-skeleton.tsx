/** D14 loading skeleton (Figma 91:1164): static blocks on bg-sunken with Signal's slow pulse
 *  (static under reduced motion). Same column widths as the page it stands in for. */
/** Shown only if loading takes longer than 150 ms (motion-spec): the skeleton starts at
 *  opacity 0 (@starting-style) and switches on after a 150 ms transition delay, so fast loads
 *  never flash it. Zero duration: an appearance, not motion. */
const DELAY = "transition-opacity duration-0 delay-150 starting:opacity-0";

function Bar({ className }: { className: string }) {
  return <div className={`rounded-input bg-sunken motion-safe:animate-pulse ${className}`} />;
}

export function DocPageSkeleton() {
  return (
    <div className={`flex gap-docs-gap ${DELAY}`} aria-busy="true" aria-label="Loading page">
      <div className="flex w-docs-content min-w-0 flex-col gap-6 [[data-density=floor]_&]:w-full">
        <Bar className="h-4 w-64" />
        <div className="flex flex-col gap-4 border-b border-subtle pb-8">
          <Bar className="h-6 w-40" />
          <Bar className="h-10 w-3/4" />
          <Bar className="h-5 w-full" />
          <Bar className="h-5 w-5/6" />
          <Bar className="h-14 w-full rounded-card" />
        </div>
        <Bar className="mt-6 h-8 w-1/3" />
        {[0, 1, 2].map((i) => (
          <div key={i} className="flex flex-col gap-3">
            <Bar className="h-4 w-full" />
            <Bar className="h-4 w-11/12" />
            <Bar className="h-4 w-4/5" />
          </div>
        ))}
        <Bar className="h-48 w-full rounded-card" />
      </div>
      <div className="hidden w-docs-toc flex-col gap-3 xl:flex [[data-density=floor]_&]:hidden">
        <Bar className="h-3 w-24" />
        {[0, 1, 2, 3, 4].map((i) => (
          <Bar key={i} className="h-4 w-40" />
        ))}
      </div>
    </div>
  );
}

/** Home / track / Academy: header + card grid. */
export function ListPageSkeleton() {
  return (
    <div className={`flex w-docs-content flex-col gap-8 ${DELAY}`} aria-busy="true" aria-label="Loading page">
      <div className="flex flex-col gap-3">
        <Bar className="h-3 w-16" />
        <Bar className="h-10 w-2/3" />
        <Bar className="h-5 w-full" />
      </div>
      <Bar className="h-28 w-full rounded-card" />
      <div className="grid grid-cols-2 gap-6">
        {[0, 1, 2, 3].map((i) => (
          <Bar key={i} className="h-44 rounded-card" />
        ))}
      </div>
    </div>
  );
}
