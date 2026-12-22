const STEPS = ["Complaint", "Plant data", "Affected parts", "Check"];
const FIELDS = [
  ["Customer", "OEM-A"],
  ["Complaint reference", "CC-2026-118"],
  ["Defect", "Crack (CRK-01)"],
] as const;

/** Drawn, not a screenshot: the first screen of Raise an NCR (features/ncr/raise/raise-flow.tsx),
 *  with the demo complaint. If that screen's steps or labels change, change them here. */
export function RaiseNcrPicture() {
  return (
    <div
      role="img"
      aria-label="The first of four screens, Complaint. It asks what the customer reported: customer OEM-A, complaint reference CC-2026-118, defect Crack (CRK-01)."
      className="rounded-2xl border border-subtle p-5 sm:p-8"
    >
      <div className="grid grid-cols-4 gap-2">
        {STEPS.map((s, i) => (
          <span key={s} className={`border-t-4 pt-2 ${i === 0 ? "border-accent-bg type-docs-small-strong text-fg-primary" : "border-default type-docs-small text-fg-secondary"}`}>
            {s}
          </span>
        ))}
      </div>
      <span className="block pt-7 pb-5 type-docs-h3 text-fg-primary">What did the customer report?</span>
      <div className="grid gap-4 sm:grid-cols-3">
        {FIELDS.map(([label, value]) => (
          <span key={label} className="flex flex-col gap-1.5">
            <span className="type-docs-caption text-fg-secondary">{label}</span>
            <span className="flex h-11 items-center rounded-input border border-control px-3.5 type-docs-small text-fg-primary">{value}</span>
          </span>
        ))}
      </div>
    </div>
  );
}
