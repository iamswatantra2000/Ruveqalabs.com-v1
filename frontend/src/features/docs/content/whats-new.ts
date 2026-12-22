import { GLOSSARY_HREF, listGlossary } from "./glossary";

/** D01 "What's new" rail: the latest docs changes, newest first. Edit by hand until the
 *  What's new section has release-note pages to read this from. Server only. */
export function getWhatsNew(): { date: string; title: string; href: string }[] {
  return [
    { date: "2026-12-22", title: "Catch a process drifting", href: "/docs/product/spc-drift-early-warning" },
    { date: "2026-12-22", title: "Find your biggest defects", href: "/docs/product/defect-pareto" },
    { date: "2026-12-22", title: "Reading a Pareto chart", href: "/docs/quality/pareto-charts" },
    { date: "2026-12-13", title: "Guides for NCRs and containment", href: "/docs/product/raise-an-ncr" },
    { date: "2026-12-13", title: "Write an 8D report your customer accepts", href: "/docs/quality/write-an-8d-report" },
    { date: "2026-12-13", title: "Quality basics: four new pages", href: "/docs/quality/what-quality-means" },
    { date: "2026-12-12", title: "Docs reorganised into three sections", href: "/docs" },
    { date: "2026-12-06", title: "Genealogy and traceability", href: "/docs/mes/genealogy-and-traceability" },
    { date: "2026-12-06", title: `Glossary: ${listGlossary().length} terms`, href: GLOSSARY_HREF },
  ];
}
