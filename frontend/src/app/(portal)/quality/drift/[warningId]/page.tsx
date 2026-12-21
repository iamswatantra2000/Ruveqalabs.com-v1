import type { Metadata } from "next";
import Link from "next/link";

import { Act } from "@/features/drift/act";
import { Chart } from "@/features/drift/chart";
import { Parts } from "@/features/drift/parts";
import { apart, changeName, nameOf, partsLine, says } from "@/features/drift/words";
import { Crumbs, Note } from "@/features/ncr/flow-ui";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { DriftDetail, DriftParts, Me } from "@/lib/api/types";
import { dayTime } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Drift warning" };

/** One warning: the sentence, the chart, what changed around then, and the parts to check. */
export default async function Page({ params }: { params: Promise<{ warningId: string }> }) {
  const { warningId } = await params;
  const path = `/drift/${encodeURIComponent(warningId)}`;
  const [me, w] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<DriftDetail>(path)]);
  const parts = await apiGet<DriftParts>(`${path}/parts?limit=5`);
  const may = me.plants.find((p) => p.id === w.plant_id)?.permissions ?? {};
  const tz = w.time_zone;

  return (
    <PageTransition>
      <div className="flex flex-col gap-8">
        <header className="pt-rise flex flex-col gap-3">
          <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Drift warnings", href: "/quality/drift" }, { label: nameOf(w) }]} />
          <div className="flex items-end justify-between gap-8">
            <div className="flex min-w-0 flex-1 flex-col gap-3">
              <h1 className="fl-h1 break-words text-fg-primary">{says(w)}</h1>
              <p className="type-body text-fg-secondary">
                {partsLine(w)}
                {w.ended_at && ` It stopped with a change on ${dayTime(w.ended_at, tz)}.`}
              </p>
            </div>
            {w.status === "open" && may.act_on_spc === "do" && (
              <div className="flex shrink-0 items-center gap-3">
                <Act w={w} canRaise={may.raise_ncr === "do"} />
              </div>
            )}
          </div>
        </header>
        {w.status === "checked" && (
          <Note tone="success" title={`Checked by ${w.checked_by ?? "someone"}${w.checked_at ? `, ${dayTime(w.checked_at, tz)}` : ""}`}>
            {w.reason}{" "}
            {w.ncr_id && (
              <Link href={`/ncrs/${w.ncr_id}`} className="font-medium underline underline-offset-2">
                Open the NCR
              </Link>
            )}
          </Note>
        )}
        {w.status === "removed" && (
          <Note tone="info" title="This warning no longer holds">
            The plant data behind it was removed or has changed.
          </Note>
        )}
        <Chart w={w} />
        <section className="pt-rise pt-rise-3 flex flex-col gap-3">
          <h2 className="fl-h3 text-fg-primary">What changed around then</h2>
          <div className="qi-card">
            {w.changes.length ? (
              <table className="ask-table tnum">
                <thead className="sr-only">
                  <tr>
                    <th scope="col">Change</th>
                    <th scope="col">From and to</th>
                    <th scope="col">When</th>
                  </tr>
                </thead>
                <tbody>
                  {w.changes.map((c, i) => (
                    <tr key={i}>
                      <th scope="row">{changeName(c.kind)}</th>
                      <td className="text-fg-primary">{c.before && c.after ? `${c.before} to ${c.after}` : (c.after ?? c.before ?? "")}</td>
                      <td>
                        {dayTime(c.at, tz)}, {apart(c.at, w.started_at)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p className="px-8 py-5 type-body-sm text-fg-secondary">Nothing was recorded at {w.station} in the 24 hours before.</p>
            )}
          </div>
        </section>
        {parts.parts > 0 && <Parts w={w} first={parts} />}
      </div>
    </PageTransition>
  );
}
