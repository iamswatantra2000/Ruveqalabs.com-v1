import type { Metadata } from "next";
import Link from "next/link";

import { NewNcrForm } from "@/features/ncr/new-ncr-form";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Raise an NCR" };

/** S09 New NCR (Figma 6:290). */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const plants = me.plants.filter((p) => p.permissions.raise_ncr === "do").map(({ id, code, name }) => ({ id, code, name }));
  return (
    <div className="flex flex-col gap-5">
      <div>
        <p className="type-label text-fg-muted">
          <Link href="/ncrs" className="hover:text-fg-primary">
            NCRs
          </Link>{" "}
          · New NCR
        </p>
        <h1 className="type-title-1 text-fg-primary">Raise an NCR</h1>
        <p className="mt-1 type-body-sm text-fg-secondary">Tell us what went wrong. The investigation starts as soon as you create it.</p>
      </div>
      {plants.length ? (
        <NewNcrForm plants={plants} />
      ) : (
        <p className="max-w-3xl rounded-card border border-subtle bg-surface p-6 type-body-sm text-fg-secondary">
          Your role can view NCRs here but not raise them. Ask a quality engineer or your admin.
        </p>
      )}
    </div>
  );
}
