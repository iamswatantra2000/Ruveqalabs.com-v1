import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { Crumbs } from "@/features/ncr/flow-ui";
import { PageTransition } from "@/features/portal/page-transition";
import { ChooseSupplier } from "@/features/supplier/choose";
import { confirmedLots } from "@/features/supplier/words";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { Me, NcrDetail, SupplierHint } from "@/lib/api/types";

export const metadata: Metadata = { title: "Supplier" };

/** Mark the supplier that caused this NCR (docs/plans/supplier-quality.md, Figma 57:1135). */
export default async function Page({ params }: { params: Promise<{ ncrId: string }> }) {
  const { ncrId } = await params;
  const [me, ncr] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<NcrDetail>(`/ncrs/${ncrId}`)]);
  const perms = me.plants.find((p) => p.id === ncr.plant_id)?.permissions ?? {};
  if ((perms.investigate_8d !== "do" && perms.supplier_complaints !== "do") || ncr.status === "closed") notFound();
  const { items } = await apiGet<{ items: SupplierHint[] }>(`/ncrs/${ncrId}/suppliers`);
  const lots = confirmedLots(ncr.findings?.factors ?? []);
  const confirmed = items.find((h) => h.lots.some((l) => lots.includes(l)));
  const parts = ncr.serials.length;
  // The supplier card sits on the Find cause step; before Contain is done, back is the current step.
  const back = ["draft", "investigating"].includes(ncr.status) ? `/ncrs/${ncr.id}` : `/ncrs/${ncr.id}?step=1`;
  const lead = confirmed
    ? `Your 8D confirmed lot ${confirmed.lots.find((l) => lots.includes(l))} as the cause. Its supplier is picked below.`
    : items.length > 1 && items.every((h) => h.parts === parts)
      ? `Every supplier's lots are in all ${parts} parts. Pick one only if the 8D shows it.`
      : items.length
        ? "These suppliers' lots are in the NCR's parts. Pick one only if the 8D shows it."
        : "The plant data names no supplier for these parts. Type one if the 8D shows it.";

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs items={[{ label: ncr.number, href: back }, { label: "Supplier" }]} />
          <h1 className="fl-h1 text-fg-primary">Did a supplier cause this?</h1>
          <p className="type-body text-fg-secondary">{lead}</p>
        </header>
        <ChooseSupplier ncrId={ncr.id} back={back} hints={items} confirmedLots={lots} current={ncr.supplier_code ?? null} parts={parts} />
      </div>
    </PageTransition>
  );
}
