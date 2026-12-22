/** The three Docs sections and their groups (content/docs/STRUCTURE.md, approved 2026-12-12).
 *  Folder = URL segment: /docs/<section>/<slug>. A page names its group in frontmatter (`group`).
 *  Order here is the order in the left nav and on the section landing pages. */
export type Group = { id: string; label: string };
export type Section = { id: string; label: string; blurb: string; groups: readonly Group[] };

export const SECTIONS: readonly Section[] = [
  {
    id: "product",
    label: "Ruveqalabs docs",
    blurb: "How to use Ruveqalabs: NCRs, 8D investigations, tracing and containment, data imports and administration.",
    groups: [
      { id: "get-started", label: "Get started" },
      { id: "ncrs", label: "NCRs" },
      { id: "8d-investigations", label: "8D investigations" },
      { id: "trace-and-containment", label: "Trace and containment" },
      { id: "quality-tools", label: "Quality tools" },
      { id: "data-and-imports", label: "Data and imports" },
      { id: "administration", label: "Administration" },
      { id: "security-and-trust", label: "Security and trust" },
      { id: "roadmap", label: "Roadmap" },
      { id: "reference", label: "Reference" },
    ],
  },
  {
    id: "quality",
    label: "Quality intelligence",
    blurb: "Quality control from the basics to statistics, problem solving and prevention, and how data and AI change quality work.",
    groups: [
      { id: "quality-basics", label: "Quality basics" },
      { id: "quality-control-tools", label: "Quality control tools" },
      { id: "statistics", label: "Statistics for quality" },
      { id: "problem-solving", label: "Problem solving" },
      { id: "prevention", label: "Prevention" },
      { id: "standards", label: "Standards" },
      { id: "quality-intelligence", label: "Quality intelligence" },
    ],
  },
  {
    id: "mes",
    label: "MES intelligence",
    blurb: "What an MES is, the production data it records, traceability, and how MES data reaches Ruveqalabs.",
    groups: [
      { id: "mes-fundamentals", label: "MES fundamentals" },
      { id: "production-data", label: "Production data" },
      { id: "traceability", label: "Traceability" },
      { id: "getting-data-out", label: "Getting data out of an MES" },
      { id: "mes-data-in-ruveqalabs", label: "MES data in Ruveqalabs" },
    ],
  },
];

export function sectionById(id: string): Section | undefined {
  return SECTIONS.find((s) => s.id === id);
}

export function groupOf(section: string, group: string): Group | undefined {
  return sectionById(section)?.groups.find((g) => g.id === group);
}

/** Sort key: section, then group, in the order above. Unknown values sort last. */
export function rank(section: string, group: string): [number, number] {
  const si = SECTIONS.findIndex((s) => s.id === section);
  const gi = SECTIONS[si]?.groups.findIndex((g) => g.id === group) ?? -1;
  return [si < 0 ? 99 : si, gi < 0 ? 99 : gi];
}
