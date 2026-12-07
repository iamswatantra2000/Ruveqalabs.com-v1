import { getGlossaryUsedIn, glossaryLetter, listGlossary, sortedGlossary } from "@/features/docs/content/glossary";
import { InlineMd } from "@/features/docs/content/inline-md";

import { GlossaryBrowser } from "./glossary-browser";
import { GlossaryEntryView } from "./glossary-entry-interim";

/** Server half of D08: sorted entries with definitions and "Used in" links, handed to the
 *  client browser for filtering. Rendered in place of the first `<Entry>` of glossary.mdx (the
 *  rest render nothing), so the page intro stays above it and Further reading below it. */
export function GlossaryList() {
  const items = sortedGlossary().map((e) => ({
    id: e.id,
    term: e.term,
    letter: glossaryLetter(e.term),
    text: e.definition,
    node: (
      <GlossaryEntryView id={e.id} term={e.term} usedIn={getGlossaryUsedIn(e.id)}>
        <InlineMd text={e.markdown} />
      </GlossaryEntryView>
    ),
  }));
  return <GlossaryBrowser items={items} />;
}

/** MDX override for the glossary page: the first `<Entry>` (in source order) renders the whole
 *  list; the others render nothing. */
export function GlossaryEntrySlot({ id }: { id: string; term: string; children?: React.ReactNode }) {
  return listGlossary()[0]?.id === id ? <GlossaryList /> : null;
}

export const GLOSSARY_COMPONENTS = { Entry: GlossaryEntrySlot };
