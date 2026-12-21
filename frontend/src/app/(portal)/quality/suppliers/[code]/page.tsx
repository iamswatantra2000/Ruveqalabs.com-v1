import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { Crumbs, Tag } from "@/features/ncr/flow-ui";
import { stageOf } from "@/features/ncr/stage";
import { PageTransition } from "@/features/portal/page-transition";
import { count, daysFrom, periodWords, ppmWords, query } from "@/features/supplier/words";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { Me, SupplierDetail } from "@/lib/api/types";
import { day } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Supplier" };

type Props = { params: Promise<{ code: string }>; searchParams: Promise<{ days?: string }> };

/** One supplier (Figma 57:1072): one sentence, how the PPM is made, and its NCRs. */
export default async function Page({ params, searchParams }: Props) {
  const [{ code }, sp] = await Promise.all([params, searchParams]);
  const days = daysFrom(sp.days);
  const supplier = decodeURIComponent(code);
  const [me, d] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<SupplierDetail>(`/suppliers/${encodeURIComponent(supplier)}${query(days)}`)]);
  const r = d.row;
  const tz = new Map(me.plants.map((p) => [p.code, p.time_zone]));
  const built = r.ppm !== null;
  const sentence = built
    ? `${count(r.parts_reported)} bad part${r.parts_reported === 1 ? "" : "s"} in ${count(r.parts_built)} built with ${r.supplier} material. ${periodWords(days)}.`
    : `Nothing was built with ${r.supplier} material in this period, so there is no PPM. ${periodWords(days)}.`;

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Supplier quality", href: `/quality/suppliers${query(days)}` }, { label: r.supplier }]} />
          <h1 className="fl-h1 break-words text-fg-primary">{built ? `${r.supplier}: ${ppmWords(r)}` : r.supplier}</h1>
          <p className="type-body text-fg-secondary">{sentence}</p>
        </header>
        {built && (
          <section className="qi-card pt-rise pt-rise-2 flex flex-col gap-4 px-8 pb-7 pt-6">
            <h2 className="type-body font-semibold text-fg-primary">How this number is made</h2>
            <div className="tnum flex flex-wrap items-center gap-7">
              <Term big={count(r.parts_reported)} small={`parts reported on NCRs marked as ${r.supplier}`} />
              <Op>÷</Op>
              <Term big={count(r.parts_built)} small={`parts built with its ${count(r.lots)} lot${r.lots === 1 ? "" : "s"}`} />
              <Op>× 1,000,000</Op>
              <Op>=</Op>
              <Term big={count(Math.round(r.ppm!))} small="PPM" />
            </div>
          </section>
        )}
        <section className="pt-rise pt-rise-3 flex flex-col gap-3">
          <h2 className="fl-h3 text-fg-primary">NCRs marked as {r.supplier}</h2>
          {d.ncrs.length ? (
            <ul className="qi-card fl-list">
              {d.ncrs.map((n) => (
                <li key={n.id}>
                  <Link href={`/ncrs/${n.id}`} transitionTypes={["nav-forward"]} className="tnum flex items-center gap-10 px-8 py-5 duration-fast hover:bg-sunken">
                    <span className="flex min-w-0 flex-1 flex-col gap-1">
                      <span className="type-body font-semibold text-fg-primary">{n.number}</span>
                      <span className="truncate type-body-sm text-fg-secondary">{n.title}</span>
                    </span>
                    <span className="flex w-48 shrink-0 flex-col gap-1">
                      <span className="type-body font-semibold text-fg-primary">
                        {count(n.parts_reported)} part{n.parts_reported === 1 ? "" : "s"}
                      </span>
                      <span className="type-body-sm text-fg-secondary">Raised {day(n.created_at, tz.get(n.plant_code) ?? "UTC")}</span>
                    </span>
                    <span className="flex w-36 shrink-0 justify-end">
                      <Tag tone={n.status === "closed" ? "neutral" : "info"} dot={n.status !== "closed"}>
                        {stageOf(n.status)}
                      </Tag>
                    </span>
                    <ChevronRight aria-hidden size={18} strokeWidth={2} className="shrink-0 text-fg-muted" />
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="type-body text-fg-secondary">None in this period.</p>
          )}
        </section>
        <p className="type-body-sm text-fg-muted">Only a person marks a supplier as the cause, on the NCR. Clearing it there takes the NCR off this page.</p>
      </div>
    </PageTransition>
  );
}

function Term({ big, small }: { big: string; small: string }) {
  return (
    <span className="flex flex-col gap-1">
      <span className="qi-value text-fg-primary">{big}</span>
      <span className="type-body-sm text-fg-secondary">{small}</span>
    </span>
  );
}

function Op({ children }: { children: string }) {
  return <span className="qi-value font-normal text-fg-muted">{children}</span>;
}
