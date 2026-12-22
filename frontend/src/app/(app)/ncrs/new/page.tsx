import type { Metadata } from "next";

import { Calm, FlowHeader } from "@/features/ncr/flow-ui";
import { type FromDrift, RaiseFlow } from "@/features/ncr/raise/raise-flow";
import { partsLine, says, value, withUnit } from "@/features/drift/words";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { DataHealth, DefectChoice, DriftDetail, DriftParts, Me } from "@/lib/api/types";
import { dayTime } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Raise an NCR" };

const MAX_MB = 50; // backend import_max_mb

/** S09 New NCR as a guided flow with the MES import inside it (ADR-013). */
export default async function Page({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const [me, health, params] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<DataHealth>("/imports/health").catch(() => null), searchParams]);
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
  const drift = typeof params.drift === "string" ? await fromDrift(params.drift) : undefined;
  return (
    <PageTransition>
      {plants.length ? (
        <RaiseFlow plants={plants} health={health?.plants ?? []} maxMb={MAX_MB} drift={drift && plants.some((p) => p.id === drift.plantId) ? drift : undefined} />
      ) : (
        <div className="flex flex-col gap-10">
          <FlowHeader crumbs={[{ label: "Raise an NCR" }]} eyebrow="Raise an NCR" lead="Your role can't raise NCRs." />
          <Calm title="You can still read them">Ask a quality engineer to raise it, or your admin if you need access.</Calm>
        </div>
      )}
    </PageTransition>
  );
}

/** What a drift warning already knows. Only parts outside the limits are filled in, at most the 500
 *  an NCR can hold: good parts don't belong on an NCR, and the person can add more. */
async function fromDrift(id: string): Promise<FromDrift | undefined> {
  const path = `/drift/${encodeURIComponent(id)}`;
  const w = await apiGetOr404<DriftDetail>(path);
  if (w.status !== "open") return undefined;
  const { rows } = w.outside ? await apiGet<DriftParts>(`${path}/parts?limit=500`) : { rows: [] };
  return {
    id: w.id,
    plantId: w.plant_id,
    title: says(w),
    part: w.part_no ?? "",
    description: `${says(w)}, from ${withUnit(w, value(w, w.normal))} to ${withUnit(w, value(w, w.now))}, since ${dayTime(w.started_at, w.time_zone)}. ${partsLine(w)}`,
    serials: rows.filter((r) => r.outside).map((r) => r.serial_no),
  };
}
