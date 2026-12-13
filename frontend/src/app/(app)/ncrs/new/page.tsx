import type { Metadata } from "next";
import Link from "next/link";

import { RaiseFlow } from "@/features/ncr/raise/raise-flow";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Raise an NCR" };

const MAX_MB = 50; // backend import_max_mb

/** S09 New NCR as a guided flow with the MES import inside it (ADR-013). */
export default async function Page() {
  const [me, health] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<DataHealth>("/imports/health").catch(() => null)]);
  const plants = me.plants
    .filter((p) => p.permissions.raise_ncr === "do")
    .map(({ id, code, name, permissions }) => ({ id, code, name, canImport: permissions.import_data === "do" }));
  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-1.5">
        <p className="type-label text-fg-muted">
          <Link href="/ncrs" className="hover:text-fg-primary">
            NCRs
          </Link>{" "}
          · New NCR
        </p>
        <h1 className="font-display text-[28px] leading-9 font-semibold tracking-[-0.02em] text-fg-primary">Raise an NCR</h1>
      </div>
      {plants.length ? (
        <RaiseFlow plants={plants} health={health?.plants ?? []} maxMb={MAX_MB} />
      ) : (
        <p className="max-w-3xl app-card p-6 type-body-sm text-fg-secondary">
          Your role can view NCRs here but not raise them. Ask a quality engineer or your admin.
        </p>
      )}
    </div>
  );
}
