import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { Block } from "@/features/docs/case/block";
import { Cause } from "@/features/docs/case/cause";
import { Complaint } from "@/features/docs/case/complaint";
import { Fix } from "@/features/docs/case/fix";
import { CaseFrame } from "@/features/docs/case/frame";
import { Report } from "@/features/docs/case/report";
import { CASE_STEPS } from "@/features/docs/case/steps";

type Props = { params: Promise<{ step: string }> };

/** What the reader tries on each step, in the order of CASE_STEPS. */
const TRY = [Complaint, Block, Cause, Fix, Report];

export const dynamicParams = false;

export function generateStaticParams() {
  return CASE_STEPS.map((s) => ({ step: s.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { step } = await params;
  const s = CASE_STEPS.find((x) => x.slug === step);
  return s ? { title: s.question, description: s.lead } : {};
}

export default async function CaseStepPage({ params }: Props) {
  const { step } = await params;
  const index = CASE_STEPS.findIndex((s) => s.slug === step);
  const Try = TRY[index];
  if (!Try) notFound();
  return (
    <CaseFrame index={index}>
      <Try />
    </CaseFrame>
  );
}
