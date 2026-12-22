/** How fresh the plant's MES data is. Real API data only. */
import { ArrowRight, DatabaseZap } from "lucide-react";
import Link from "next/link";

import { ago } from "@/features/ncr/queue";
import type { DataHealth } from "@/lib/api/types";

const FMT = new Intl.NumberFormat("en-IN");
const plural = (n: number, one: string) => `${FMT.format(n)} ${n === 1 ? one : `${one}s`}`;

export type Freshness = {
  at: Date | null;
  stale: boolean;
  plants: number;
  parts: number;
};

export function freshnessOf(
  health: DataHealth | null,
  now: Date
): Freshness | null {
  if (!health) return null;
  let at: Date | null = null;
  for (const p of health.plants) {
    const iso = p.last_import?.loaded_at ?? p.last_import?.created_at ?? null;
    if (iso && (!at || new Date(iso) > at)) at = new Date(iso);
  }
  const parts = health.plants.reduce((s, p) => s + p.parts, 0);
  return {
    at,
    stale: !at || now.getTime() - at.getTime() > 86_400_000,
    plants: health.plants.length,
    parts,
  };
}

export function FreshnessCard({ f }: { f: Freshness | null }) {
  const text = !f
    ? "Plant data status unavailable"
    : !f.at
    ? "No plant data yet"
    : `Plant data ${ago(f.at.toISOString())} · ${plural(
        f.parts,
        "part"
      )} on record`;
  const dot =
    !f || !f.at
      ? "bg-danger-solid"
      : f.stale
      ? "bg-warning-solid"
      : "bg-success-solid";
  return (
    <section className="qi-card pt-rise pt-rise-4 flex items-center gap-3 px-5 py-3.5 type-body-sm text-fg-secondary">
      <DatabaseZap
        aria-hidden
        size={16}
        strokeWidth={1.75}
        className="shrink-0 text-fg-muted"
      />
      <span aria-hidden className={`size-2 shrink-0 rounded-full ${dot}`} />
      <span className="min-w-0 flex-1">{text}</span>
      <Link
        href="/imports"
        transitionTypes={["nav-forward"]}
        className="flex items-center gap-1.5 font-medium text-accent-fg hover:underline"
      >
        See plant data <ArrowRight aria-hidden size={14} strokeWidth={2} />
      </Link>
    </section>
  );
}
