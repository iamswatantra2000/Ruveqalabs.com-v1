/** What a person can lack the right for, by the first word of its address (page or API). */
export const PLACES: Record<string, string> = {
  quality: "Quality Intelligence",
  ncrs: "NCRs and 8D",
  imports: "Plant data",
  ask: "Traceability Q&A",
  drift: "Drift warnings",
  suppliers: "Supplier quality",
  capability: "Process capability",
  pareto: "Defect Pareto",
  mes: "MES Intelligence",
  users: "People and Employee IDs",
  plants: "Plant settings",
};

/** The page that says "this isn't open for your role", for an address this person may not open. */
export function noAccess(path: string): string {
  const at = path.split(/[/?]/)[1] ?? "";
  return `/no-access${at in PLACES ? `?to=${at}` : ""}`;
}
