"use client";

import { useRouter } from "next/navigation";

import { DocsStatusView, type StatusKind } from "./status-view";

/** Dev-only wrapper so /docs/dev-states/d14 can show each D14 state with a working Try again. */
export function DevStatus({ kind }: { kind: StatusKind }) {
  const router = useRouter();
  const path = kind === "not-found" ? "/docs/learn/genealogy-and-tracability" : "/docs/learn/genealogy-and-traceability";
  return <DocsStatusView kind={kind} path={path} onRetry={kind === "not-found" ? undefined : () => router.refresh()} />;
}
