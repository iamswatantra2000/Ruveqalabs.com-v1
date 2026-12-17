import type { Metadata } from "next";
import { redirect } from "next/navigation";

import { RaiseFlow } from "@/features/ncr/raise/raise-flow";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { DataHealth, DefectChoice, Me, NcrDetail } from "@/lib/api/types";

export const metadata: Metadata = { title: "Change an NCR" };

const MAX_MB = 50; // backend import_max_mb

/** Finish a draft, or fix the complaint and serials before the range is confirmed. It is the
 *  Raise an NCR flow, filled in; after containment the NCR's facts are frozen. */
export default async function Page({ params }: { params: Promise<{ ncrId: string }> }) {
  const { ncrId } = await params;
  const [me, health, ncr] = await Promise.all([
    apiGet<Me>("/auth/me"),
    apiGet<DataHealth>("/imports/health").catch(() => null),
    apiGetOr404<NcrDetail>(`/ncrs/${ncrId}`),
  ]);
  const plant = me.plants.find((p) => p.id === ncr.plant_id && p.permissions.raise_ncr === "do");
  if (!plant || (ncr.status !== "draft" && ncr.status !== "investigating")) redirect(`/ncrs/${ncr.id}`);
  const { id, code, name, permissions } = plant;
  const defects = await apiGet<{ items: DefectChoice[] }>(`/plants/${id}/defects`);
  return (
    <PageTransition>
      <RaiseFlow ncr={ncr} plants={[{ id, code, name, canImport: permissions.import_data === "do", defects: defects.items }]} health={health?.plants ?? []} maxMb={MAX_MB} />
    </PageTransition>
  );
}
