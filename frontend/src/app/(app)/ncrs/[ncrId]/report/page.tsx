import type { Metadata } from "next";
import Link from "next/link";

import { dueDay, Glance, KindTag, PdfLink, ReportSection, SECTION_TITLES, WordLink } from "@/features/eightd/report-parts";
import { btn, FlowHeader } from "@/features/ncr/flow-ui";
import { dayTime, defectName } from "@/features/ncr/ui";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGetOr404 } from "@/lib/api/server";
import type { NcrDetail } from "@/lib/api/types";

export const metadata: Metadata = { title: "8D report" };

type Props = { params: Promise<{ ncrId: string }> };

/** The 8D as one printable page (Figma 12), with PDF and Word downloads. Filling a
 *  customer's own template comes with the first pilot (D-001). */
export default async function Page({ params }: Props) {
  const { ncrId } = await params;
  const ncr = await apiGetOr404<NcrDetail>(`/ncrs/${ncrId}`);
  const machines = [...new Set((ncr.findings?.factors ?? []).filter((f) => f.decision === "confirmed").flatMap((f) => f.change?.equipment_id ?? []))];
  const facts: [string, string | null][] = [
    ["Customer", ncr.customer],
    ["Complaint", ncr.complaint_ref],
    ["Part", ncr.part_no],
    ncr.by_hand ? ["Machine", machines.join(", ") || null] : ["Line", ncr.line],
    ["Defect", defectName(ncr.defect_code)],
    ["Written by", ncr.submitted_at ? (ncr.people.submitted_by ?? null) : null],
    ["Approved by", ncr.approved_at ? (ncr.people.approved_by ?? null) : null],
  ];
  return (
    <PageTransition>
      <article className="flex flex-col gap-10">
        <FlowHeader
          crumbs={[{ label: "NCRs", href: "/ncrs" }, { label: ncr.number, href: `/ncrs/${ncr.id}` }, { label: "8D report" }]}
          eyebrow={`8D report · ${ncr.number}`}
          lead={`${ncr.title}.`}
          rest={ncr.closed_at ? `Closed ${dayTime(ncr.closed_at, ncr.time_zone)}.` : ncr.approved_at ? `Approved ${dayTime(ncr.approved_at, ncr.time_zone)}.` : "Not approved yet."}
        >
          <Link href={`/ncrs/${ncr.id}`} transitionTypes={["nav-back"]} className={btn.ghost}>
            Back to the NCR
          </Link>
          <WordLink id={ncr.id} />
          <PdfLink id={ncr.id} primary />
        </FlowHeader>
        <dl className="pt-rise pt-rise-2 flex flex-wrap gap-x-12 gap-y-5">
          {facts
            .filter(([, v]) => v)
            .map(([k, v]) => (
              <div key={k} className="flex flex-col gap-1">
                <dt className="type-caption text-fg-muted">{k}</dt>
                <dd className="type-body font-semibold text-fg-primary">{v}</dd>
              </div>
            ))}
        </dl>
        <div className="pt-rise pt-rise-3 flex flex-col gap-6">
          {!ncr.by_hand && <Glance ncr={ncr} />}
          <div className="qi-card fl-list">
            {Object.keys(SECTION_TITLES).map((id) => (
              <div key={id} className="px-8 py-8 sm:px-12">
                <ReportSection ncr={ncr} id={id} />
              </div>
            ))}
          </div>
          {ncr.actions.length > 0 && (
            <ul aria-label="Actions" className="qi-card fl-list">
              {ncr.actions.map((a) => (
                <li key={a.id} className="flex items-start justify-between gap-6 px-8 py-6 sm:px-12">
                  <div className="flex min-w-0 flex-col gap-1.5">
                    <span className="type-body font-semibold text-fg-primary">{a.title}</span>
                    <span className="type-body-sm text-fg-muted">
                      {a.owner} · due {dueDay(a.due_on)} · {a.status === "done" ? `Result: ${a.evidence}` : "Open"}
                    </span>
                  </div>
                  <KindTag kind={a.kind} />
                </li>
              ))}
            </ul>
          )}
        </div>
      </article>
    </PageTransition>
  );
}
