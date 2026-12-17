import type { Metadata } from "next";

import { Calm, FlowHeader } from "@/features/ncr/flow-ui";
import { RaiseFlow } from "@/features/ncr/raise/raise-flow";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, DefectChoice, Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Raise an NCR" };

const MAX_MB = 50; // backend import_max_mb

/** S09 New NCR as a guided flow with the MES import inside it (ADR-013). */
export default async function Page() {
  const [me, health] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<DataHealth>("/imports/health").catch(() => null)]);
  const plants = await Promise.all(
    me.plants
      .filter((p) => p.permissions.raise_ncr === "do")
      .map(async ({ id, code, name, permissions }) => ({
        id,
        code,
        name,
        canImport: permissions.import_data === "do",
        defects: (await apiGet<{ items: DefectChoice[] }>(`/plants/${id}/defects`)).items,
      })),
  );
  return (
    <PageTransition>
      {plants.length ? (
        <RaiseFlow plants={plants} health={health?.plants ?? []} maxMb={MAX_MB} />
      ) : (
        <div className="flex flex-col gap-10">
          <FlowHeader crumbs={[{ label: "Raise an NCR" }]} eyebrow="Raise an NCR" lead="Your role can't raise NCRs." />
          <Calm title="You can still read them">Ask a quality engineer to raise it, or your admin if you need access.</Calm>
        </div>
      )}
    </PageTransition>
  );
}
