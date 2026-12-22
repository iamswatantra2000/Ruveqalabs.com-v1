import type { Metadata } from "next";

import { DueAccess } from "@/features/ncr/due-date";
import { Workspace } from "@/features/ncr/workspace";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { Me, NcrDetail, Trace } from "@/lib/api/types";

export const metadata: Metadata = { title: "NCR" };

type Props = { params: Promise<{ ncrId: string }>; searchParams: Promise<{ pick?: string; step?: string }> };

/** NCR workspace (Figma 07–11). While investigating, the trace is computed live (and `?pick=`
 *  shows another candidate range); once contained, the frozen range comes with the NCR. */
export default async function Page({ params, searchParams }: Props) {
  const [{ ncrId }, { pick, step }] = await Promise.all([params, searchParams]);
  const [me, ncr] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<NcrDetail>(`/ncrs/${ncrId}`)]);
  const trace = ncr.status === "investigating" ? await apiGet<Trace>(`/ncrs/${ncrId}/trace${pick ? `?pick=${encodeURIComponent(pick)}` : ""}`) : null;
  const perms = me.plants.find((p) => p.id === ncr.plant_id)?.permissions ?? {};
  return (
    <PageTransition>
    <DueAccess canSet={["raise_ncr", "investigate_8d", "approve_8d"].some((k) => perms[k as keyof typeof perms] === "do")}>
    <Workspace
      ncr={ncr}
      trace={trace}
      canRaise={perms.raise_ncr === "do"}
      canBlock={perms.block_stock === "do"}
      canTick={perms.block_stock === "do" || perms.sign_handover === "do"}
      canInvestigate={perms.investigate_8d === "do"}
      canApprove={perms.approve_8d === "do"}
      canMarkSupplier={perms.investigate_8d === "do" || perms.supplier_complaints === "do"}
      meId={me.user.id}
      view={step && /^[0-4]$/.test(step) ? Number(step) : null}
    />
    </DueAccess>
    </PageTransition>
  );
}
