import Link from "next/link";

import { btn } from "@/features/ncr/flow-ui";
import type { NcrDetail } from "@/lib/api/types";

/** On the NCR's cause step (Figma 57:1198): the supplier a person marked, or the question. */
export function SupplierCard({ ncr, canMark }: { ncr: NcrDetail; canMark: boolean }) {
  const code = ncr.supplier_code ?? null;
  const open = ncr.status !== "closed";
  if (!code && !(canMark && open)) return null;
  const href = `/ncrs/${ncr.id}/supplier`;
  return (
    <section className="qi-card flex items-center gap-6 px-8 py-6">
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <h2 className="type-body font-semibold text-fg-primary">{code ? `Supplier: ${code}` : "Did a supplier cause this?"}</h2>
        <p className="type-body-sm text-fg-secondary">
          {code ? (
            <>
              Counts in {code}&apos;s PPM.{" "}
              <Link href={`/quality/suppliers/${encodeURIComponent(code)}`} className="font-medium text-fg-primary underline-offset-2 hover:underline">
                See {code} on Supplier quality
              </Link>
            </>
          ) : (
            "Mark it only when the 8D shows it. It then counts in that supplier's PPM."
          )}
        </p>
      </div>
      {canMark && open && (
        <Link href={href} transitionTypes={["nav-forward"]} className={btn.ghostSm}>
          {code ? "Change" : "Choose"}
        </Link>
      )}
    </section>
  );
}
