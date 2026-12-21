import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { btn, Calm, Crumbs } from "@/features/ncr/flow-ui";
import { PageTransition } from "@/features/portal/page-transition";
import { daysFrom, lotsWords, ncrWords, partsWords, PERIODS, periodWords, ppmWords, query } from "@/features/supplier/words";
import { apiGet } from "@/lib/api/server";
import type { Me, SupplierList, SupplierRow } from "@/lib/api/types";

export const metadata: Metadata = { title: "Supplier quality" };

type Props = { searchParams: Promise<{ days?: string }> };

/** Supplier quality (docs/plans/supplier-quality.md, Figma 57:1009): one row per supplier,
 *  worst PPM first. The app never blames: an NCR counts only once a person marked it. */
export default async function Page({ searchParams }: Props) {
  const days = daysFrom((await searchParams).days);
  const [me, d] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<SupplierList>(`/suppliers${query(days)}`)]);
  if (!me.plants.some((p) => p.permissions.supplier_complaints)) notFound();
  const withNcr = d.suppliers.filter((s) => s.ncrs_open + s.ncrs_closed > 0).length;
  const none = d.suppliers.length === 0;
  const title = none && !days ? "Supplier quality" : withNcr ? `${withNcr} supplier${withNcr === 1 ? " has" : "s have"} an NCR` : "No supplier has an NCR";

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Supplier quality" }]} />
          <div className="flex items-center justify-between gap-8">
            <h1 className="fl-h1 text-fg-primary">{title}</h1>
            {!(none && !days) && (
              <div className="flex shrink-0 items-center gap-4">
                <nav aria-label="Period" className="flex gap-0.5 rounded-[10px] bg-sunken p-[3px]">
                  {PERIODS.map((p) => {
                    const on = p.days === days;
                    return (
                      <Link
                        key={p.label}
                        href={`/quality/suppliers${query(p.days)}`}
                        aria-current={on ? "page" : undefined}
                        className={`flex h-[42px] items-center rounded-[8px] px-3.5 type-body-sm duration-fast ${on ? "border border-subtle bg-surface font-medium text-fg-primary" : "text-fg-secondary hover:text-fg-primary"}`}
                      >
                        {p.label}
                      </Link>
                    );
                  })}
                </nav>
                <a href={`/api/suppliers/download.csv${query(days)}`} download className={btn.ghost}>
                  Download
                </a>
              </div>
            )}
          </div>
        </header>
        {none ? (
          <Calm
            title={days ? `No supplier material in the ${periodWords(days).toLowerCase()}` : "No suppliers in the plant data yet"}
            action={
              !days && (
                <Link href="/imports" className={btn.ghost}>
                  Match your columns
                </Link>
              )
            }
          >
            {days ? "Choose a longer period, or All." : "Ruveqalabs reads suppliers from the Supplier column of a plant file. None of the files loaded so far has one."}
          </Calm>
        ) : (
          <ul className="qi-card fl-list pt-rise pt-rise-2">
            {d.suppliers.map((s) => (
              <li key={s.supplier}>
                <Row s={s} days={days} />
              </li>
            ))}
          </ul>
        )}
        {!none && (
          <p className="type-body-sm text-fg-muted">
            PPM counts only NCRs where someone marked the supplier as the cause. {periodWords(days)}.
          </p>
        )}
      </div>
    </PageTransition>
  );
}

function Row({ s, days }: { s: SupplierRow; days: number | null }) {
  const [ncr, closed] = ncrWords(s);
  return (
    <Link
      href={`/quality/suppliers/${encodeURIComponent(s.supplier)}${query(days)}`}
      transitionTypes={["nav-forward"]}
      className="tnum flex items-center gap-10 px-8 py-6 duration-fast hover:bg-sunken"
    >
      <span className="flex w-64 shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{s.supplier}</span>
        <span className="type-body-sm text-fg-secondary">{lotsWords(s, days)}</span>
      </span>
      <span className="flex w-56 shrink-0 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{ppmWords(s)}</span>
        <span className="type-body-sm text-fg-secondary">{partsWords(s, days)}</span>
      </span>
      <span className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{ncr}</span>
        <span className="type-body-sm text-fg-secondary">{closed}</span>
      </span>
      <ChevronRight aria-hidden size={18} strokeWidth={2} className="shrink-0 text-fg-muted" />
    </Link>
  );
}
