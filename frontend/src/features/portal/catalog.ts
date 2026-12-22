import type { Me } from "@/lib/api/types";

/** The product catalog behind the portal (ADR-012 flow): dashboard → section → tool → sub-app.
 *  Only Quality Intelligence is live; other sections join this list when they are built.
 *  MES data has no tile: the import lives inside Raise an NCR (ADR-013).
 *  Access here only decides what a tile shows. Every API call is checked again on the server. */

export type ToolId = "ncr-8d" | "trace-qa" | "spc-drift" | "supplier" | "capability" | "pareto" | "pfmea";

export type Tool = {
  id: ToolId;
  title: string;
  /** One line, what it does for the engineer (no feature lists). */
  body: string;
  /** Where the sub-app opens. Absent: not built yet ("Coming next"). */
  href?: string;
  /** Opens if any of these actions reaches "view" or "do" in any of the user's plants. */
  needs?: string[];
};

export type Section = {
  id: "quality";
  title: string;
  body: string;
  href: string;
  tools: Tool[];
};

export const QUALITY: Section = {
  id: "quality",
  title: "Quality Intelligence",
  body: "Root cause, 8D and CAPA from your MES evidence, so each defect is solved once.",
  href: "/quality",
  tools: [
    {
      id: "ncr-8d",
      title: "NCRs and 8D",
      body: "Raise a complaint, find the cause and sign the 8D.",
      href: "/home",
      needs: ["raise_ncr", "investigate_8d"],
    },
    {
      id: "trace-qa",
      title: "Traceability Q&A",
      body: "Ask where a lot, part or tool went, in plain words.",
      href: "/ask",
      needs: ["ask_mes"],
    },
    {
      id: "spc-drift",
      title: "Drift warnings",
      body: "See when a measurement creeps or jumps, before parts go bad.",
      href: "/quality/drift",
      needs: ["act_on_spc"],
    },
    {
      id: "supplier",
      title: "Supplier quality",
      body: "PPM and NCRs for every supplier, counted from your parts.",
      href: "/quality/suppliers",
      needs: ["supplier_complaints"],
    },
    {
      id: "capability",
      title: "Process capability",
      body: "Cp and Cpk for every measurement, so you know which process can hold its limits.",
      href: "/quality/capability",
      needs: ["act_on_spc"],
    },
    {
      id: "pareto",
      title: "Defect Pareto",
      body: "The few defects behind most rejected parts, and which one is rising this week.",
      href: "/quality/pareto",
      needs: ["investigate_8d"],
    },
    { id: "pfmea", title: "PFMEA gap finder", body: "Checks your PFMEA against real failures." },
  ],
};

/** Sections on the dashboard, in order. Quality only for now (13 Dec decision). */
export const SECTIONS: Section[] = [QUALITY];

export type ToolState = "open" | "no-access" | "soon";

export function toolState(tool: Tool, me: Me): ToolState {
  if (!tool.href) return "soon";
  if (!tool.needs) return "open";
  const reach = me.plants.some((p) => tool.needs!.some((a) => p.permissions[a] !== undefined));
  return reach ? "open" : "no-access";
}

/** Tools a person can open now, for the dashboard count. */
export function openTools(section: Section, me: Me): Tool[] {
  return section.tools.filter((t) => toolState(t, me) === "open");
}
