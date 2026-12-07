import { notFound } from "next/navigation";

import { DocPageSkeleton } from "@/features/docs/shell/doc-skeleton";
import { DevStatus } from "@/features/docs/shell/dev-status";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

/** Dev / fidelity only: D14 states on demand (`?state=not-found | offline | render-error | loading`).
 *  404 in production. */
export default async function D14States({ searchParams }: Props) {
  if (process.env.NODE_ENV === "production") notFound();
  const state = (await searchParams).state;
  if (state === "loading") return <DocPageSkeleton />;
  const kind = state === "offline" || state === "render-error" ? state : "not-found";
  return <DevStatus kind={kind} />;
}
