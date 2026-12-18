"use client";

import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";

import { ApiError } from "@/lib/api/types";

/** POST/PUT helper: busy flag, error text, refresh on success. */
export function useAct() {
  const router = useRouter();
  const pathname = usePathname();
  const [busy, setBusy] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  /** `advance`: the NCR moved to its next step, so drop ?step= and show the new current step. */
  async function run(key: string, call: () => Promise<unknown>, advance = false): Promise<boolean> {
    setBusy(key);
    setProblem(null);
    try {
      await call();
      if (advance) router.replace(pathname);
      router.refresh();
      return true;
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
      return false;
    } finally {
      setBusy(null);
    }
  }
  return { busy, problem, run };
}
