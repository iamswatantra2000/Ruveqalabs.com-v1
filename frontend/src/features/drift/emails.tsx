"use client";

import { useState } from "react";

import { apiPut } from "@/lib/api/client";

/** Drift emails for this person, saved at once. */
export function Emails({ initial }: { initial: boolean }) {
  const [on, setOn] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  async function flip() {
    setBusy(true);
    setFailed(false);
    setOn(!on);
    try {
      await apiPut("/drift/emails", { on: !on });
    } catch {
      setOn(on);
      setFailed(true);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="flex flex-col items-end">
      <button type="button" role="switch" aria-checked={on} disabled={busy} onClick={() => void flip()} className="flex min-h-12 items-center gap-3 type-body-sm text-fg-secondary">
        Email me new warnings
        <span aria-hidden className={`flex h-6 w-11 items-center rounded-full border p-[2px] duration-fast ${on ? "justify-end border-transparent bg-[var(--fg-primary)]" : "justify-start border-strong bg-sunken"}`}>
          <span className={`size-[18px] rounded-full ${on ? "bg-[var(--bg-canvas)]" : "bg-[var(--fg-muted)]"}`} />
        </span>
      </button>
      {failed && (
        <p role="alert" className="type-caption text-danger-fg">
          That didn&apos;t save. Try again.
        </p>
      )}
    </div>
  );
}
