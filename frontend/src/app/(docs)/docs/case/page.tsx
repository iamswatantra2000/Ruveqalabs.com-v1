import { redirect } from "next/navigation";

import { CASE_STEPS, stepHref } from "@/features/docs/case/steps";

export default function CaseIndex() {
  redirect(stepHref(CASE_STEPS[0]!.slug));
}
