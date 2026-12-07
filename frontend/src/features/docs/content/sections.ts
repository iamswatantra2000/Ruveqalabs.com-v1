/** Left-nav order, from content/docs/README.md "Sections". Folder = URL segment. */
export type NavGroup = "Start here" | "Using Ruveqalabs today" | "Planned" | "Look things up";

export type Section = { id: string; label: string; group: NavGroup };

export const SECTIONS: readonly Section[] = [
  { id: "get-started", label: "Get started", group: "Start here" },
  { id: "learn", label: "Learn quality and MES", group: "Start here" },
  { id: "academy", label: "Academy", group: "Start here" },
  { id: "ncrs-and-8ds", label: "NCRs and 8Ds", group: "Using Ruveqalabs today" },
  { id: "data-and-imports", label: "Data and imports", group: "Using Ruveqalabs today" },
  { id: "documents", label: "Documents", group: "Using Ruveqalabs today" },
  { id: "floor-tablet", label: "Floor tablet", group: "Using Ruveqalabs today" },
  { id: "administration", label: "Administration", group: "Using Ruveqalabs today" },
  { id: "audit-and-trust", label: "Audit and trust", group: "Using Ruveqalabs today" },
  { id: "planned", label: "Planned modules", group: "Planned" },
  { id: "reference", label: "Reference", group: "Look things up" },
  { id: "whats-new", label: "What's new", group: "Look things up" },
  { id: "help", label: "Help", group: "Look things up" },
];

export const NAV_GROUPS: readonly NavGroup[] = ["Start here", "Using Ruveqalabs today", "Planned", "Look things up"];

export function sectionById(id: string): Section | undefined {
  return SECTIONS.find((s) => s.id === id);
}
