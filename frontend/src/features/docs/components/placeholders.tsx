/** What is left of the foundation placeholders (owner: Nisha). Every other MDX component now
 *  has a real file in this folder; only the glossary <Entry> stays here, because the glossary
 *  page swaps it for Rohan's sorted list and the plain version is its no-JS fallback. */
import type { ReactNode } from "react";

export function Entry({ id, term, children }: { id: string; term: string; children?: ReactNode }) {
  return (
    <section id={id} className="scroll-mt-24">
      <h2 className="type-docs-h3 text-fg-primary">{term}</h2>
      <div>{children}</div>
    </section>
  );
}
