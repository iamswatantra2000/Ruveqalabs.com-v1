import type { Metadata } from "next";
import Link from "next/link";

import { PdfLink, ReportView } from "@/features/eightd/stages";
import { StatusChip } from "@/features/ncr/status-chip";
import { dayTime, defectName } from "@/features/ncr/ui";
import { apiGet } from "@/lib/api/server";
import type { NcrDetail } from "@/lib/api/types";

export const metadata: Metadata = { title: "8D report" };

type Props = { params: Promise<{ ncrId: string }> };

/** The 8D as one printable page (browser print → PDF). Word export to the customer's template
 *  comes later (D-001). */
export default async function Page({ params }: Props) {
  const { ncrId } = await params;
  const ncr = await apiGet<NcrDetail>(`/ncrs/${ncrId}`);
  const meta = [
    ncr.complaint_ref && `Complaint ${ncr.complaint_ref}`,
    ncr.customer,
    ncr.part_no && `Part ${ncr.part_no}`,
    ncr.line && `Line ${ncr.line}`,
    ncr.defect_code && `${ncr.defect_code} ${defectName(ncr.defect_code)}`,
  ].filter(Boolean);
  return (
    <article className="mx-auto flex max-w-4xl flex-col gap-6">
      <div className="flex items-center justify-between gap-3 print:hidden">
        <Link href={`/ncrs/${ncr.id}`} className="type-body-sm text-fg-muted hover:text-fg-primary hover:underline">
          ← Back to {ncr.number}
        </Link>
        <PdfLink id={ncr.id} />
      </div>
      <header className="flex flex-col gap-2 border-b border-default pb-4">
        <p className="type-label text-fg-muted">8D report</p>
        <div className="flex items-center gap-2">
          <span className="type-id text-fg-secondary">{ncr.number}</span>
          <StatusChip status={ncr.status} />
        </div>
        <h1 className="font-display text-[26px] leading-9 font-semibold text-fg-primary">{ncr.title}</h1>
        <p className="type-body-sm text-fg-secondary">{meta.join(" · ")}</p>
        <p className="type-caption text-fg-muted">
          {ncr.submitted_at && `Written by ${ncr.people.submitted_by ?? "—"} · ${dayTime(ncr.submitted_at)}`}
          {ncr.approved_at && ` · Approved by ${ncr.people.approved_by ?? "—"} · ${dayTime(ncr.approved_at)}`}
          {ncr.closed_at && ` · Closed ${dayTime(ncr.closed_at)}`}
        </p>
      </header>
      <ReportView ncr={ncr} />
      {ncr.actions.length > 0 && (
        <section className="flex flex-col gap-2">
          <h2 className="type-title-3 text-fg-primary">Actions</h2>
          <table className="w-full type-body-sm">
            <thead className="text-left text-fg-muted">
              <tr>
                <th className="py-1 pr-3 font-medium">Kind</th>
                <th className="py-1 pr-3 font-medium">Action</th>
                <th className="py-1 pr-3 font-medium">Owner</th>
                <th className="py-1 pr-3 font-medium">Due</th>
                <th className="py-1 font-medium">Done / checked</th>
              </tr>
            </thead>
            <tbody className="text-fg-primary">
              {ncr.actions.map((a) => (
                <tr key={a.id} className="border-t border-subtle align-top">
                  <td className="py-1.5 pr-3 capitalize">{a.kind}</td>
                  <td className="py-1.5 pr-3">{a.title}</td>
                  <td className="py-1.5 pr-3">{a.owner}</td>
                  <td className="py-1.5 pr-3 tnum">{a.due_on}</td>
                  <td className="py-1.5">{a.status === "done" ? a.evidence : "Open"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </article>
  );
}
