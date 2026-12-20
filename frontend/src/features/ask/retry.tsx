"use client";

import { useRouter } from "next/navigation";
import { useTransition } from "react";

import { btn, Spin } from "@/features/ncr/flow-ui";

export function Retry() {
  const router = useRouter();
  const [busy, start] = useTransition();
  return (
    <button type="button" className={btn.primary} disabled={busy} onClick={() => start(() => router.refresh())}>
      <Spin on={busy} /> Try again
    </button>
  );
}
