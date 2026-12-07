import type { ReactNode } from "react";

import { TermPopover } from "./term-popover";

/** <Term id="ncr">NCR</Term> (Docs/Term 69:1557). Async server wrapper: looks the definition up
 *  in the glossary (an unknown id throws, so the build fails) and hands it to the client
 *  popover. The glossary is imported lazily: glossary.ts imports the loader, which imports this
 *  map, and a static import closes that cycle (components came out undefined in dev). */
export async function Term({ id, children }: { id: string; children?: ReactNode }) {
  const { getGlossaryEntry } = await import("./glossary-bridge");
  const entry = getGlossaryEntry(id);
  return (
    <TermPopover id={id} term={entry.term} definition={entry.definition}>
      {children}
    </TermPopover>
  );
}
