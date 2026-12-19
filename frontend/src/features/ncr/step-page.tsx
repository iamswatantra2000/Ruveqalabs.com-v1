"use client";

import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { DueDate } from "./due-date";
import { FlowHeader, Problem, StepBar } from "./flow-ui";
import { History } from "./history";
import { STAGES } from "./stage";
import { stageProgress } from "./stage-progress";
import type { NcrDetail } from "@/lib/api/types";

const CURRENT: Record<string, number> = { draft: 0, investigating: 0, contained: 1, drafting: 2, in_review: 3, approved: 4, closed: 5 };

/** Where the NCR is (0–4, 5 when closed). */
export const currentStep = (ncr: NcrDetail) => CURRENT[ncr.status] ?? 0;

/** One step of an NCR: the sentence, its actions on the right, the five-step bar, the body.
 *  Each step brings its own sentence and actions, because only it knows its state. */
export function StepPage({
  ncr,
  shown,
  lead,
  rest,
  actions,
  problem = null,
  children,
}: {
  ncr: NcrDetail;
  shown: number;
  lead: string;
  rest?: string;
  actions?: ReactNode;
  problem?: string | null;
  children: ReactNode;
}) {
  const pathname = usePathname();
  const current = currentStep(ncr);
  const progress = stageProgress(ncr, current);
  return (
    <div className="flex flex-col gap-10">
      <FlowHeader
        crumbs={[{ label: "NCRs", href: "/ncrs" }, { label: ncr.number }]}
        eyebrow={[ncr.title, ncr.customer, ncr.complaint_ref].filter(Boolean).join(" · ")}
        lead={lead}
        rest={rest}
      >
        {actions}
      </FlowHeader>
      <DueDate ncr={ncr} />
      <StepBar
        label="Investigation steps"
        current={current}
        shown={shown}
        steps={STAGES.map((label, i) => ({
          label,
          ...progress[i]!,
          href: i <= current && i !== shown ? (i === Math.min(current, 4) ? pathname : `${pathname}?step=${i}`) : undefined,
        }))}
      />
      <Problem text={problem} />
      {children}
      <History ncr={ncr} />
    </div>
  );
}
