import { GLOSSARY_HREF, listGlossary } from "./glossary";

/** D01 "What's new" rail: the latest docs changes, newest first. Edit by hand until the
 *  What's new section has release-note pages to read this from. Server only. */
export function getWhatsNew(): { date: string; title: string; href: string }[] {
  return [
    { date: "2026-12-06", title: "Lesson 9: Genealogy and traceability", href: "/docs/learn/genealogy-and-traceability" },
    { date: "2026-12-06", title: `Glossary: ${listGlossary().length} terms`, href: GLOSSARY_HREF },
    { date: "2026-12-05", title: "Quick start: your first 8D", href: "/docs/get-started/quick-start" },
  ];
}
