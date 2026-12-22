import type { Me } from "@/lib/api/types";

/** Who sees the People screen (view) and who may issue IDs (do). The API checks again. */
export function peopleAccess(me: Me): "do" | "view" | null {
  const got = me.plants.map((p) => p.permissions.manage_users).filter(Boolean);
  return got.includes("do") ? "do" : got.length ? "view" : null;
}

const ROLE: Record<string, string> = {
  admin: "Admin",
  quality_engineer: "Quality engineer",
  quality_head: "Quality head",
  process_engineer: "Process engineer",
  production_supervisor: "Supervisor",
  plant_head: "Plant head",
  supplier_quality_engineer: "Supplier QE",
  auditor: "Auditor",
  mes_engineer: "MES engineer (IT)",
};
export const roleName = (r: string) => ROLE[r] ?? r.replace(/_/g, " ");
