/** Docs/Type pill (Figma 68:250). The Diátaxis page type. Neutral on purpose, because a type is not
 *  a status: bg-raised, border-subtle, Docs/Caption in fg-secondary (Docs/Small in floor density). */
const TYPE_LABEL: Record<string, string> = {
  lesson: "Lesson",
  tutorial: "Tutorial",
  "how-to": "How-to",
  explanation: "Explanation",
  reference: "Reference",
  "release-note": "Release note",
};

export function TypePill({ type }: { type: string }) {
  return (
    <span className="inline-flex shrink-0 items-center rounded-input border border-subtle bg-raised px-2 py-0.5 type-docs-caption text-fg-secondary [[data-density=floor]_&]:type-docs-small">
      {TYPE_LABEL[type] ?? type}
    </span>
  );
}
