"use client";

import Link from "next/link";
import { useRef, useState } from "react";

import { btn, Problem, Spin } from "@/features/ncr/flow-ui";
import { useAct } from "@/features/eightd/use-act";
import { apiPost } from "@/lib/api/client";
import type { DriftDetail } from "@/lib/api/types";

/** The two ways on: check it off with a reason, or raise an NCR with the parts filled in. */
export function Act({ w, canRaise }: { w: DriftDetail; canRaise: boolean }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [reason, setReason] = useState("");
  const { busy, problem, run } = useAct();
  return (
    <>
      <button type="button" className={canRaise ? btn.ghost : btn.primary} onClick={() => dialog.current?.showModal()}>
        Mark as checked
      </button>
      {canRaise && (
        <Link href={`/ncrs/new?drift=${w.id}`} transitionTypes={["nav-forward"]} className={btn.primary}>
          Raise an NCR
        </Link>
      )}
      <dialog ref={dialog} aria-labelledby="drift-found" className="pt-dialog">
        <form
          className="flex flex-col gap-5"
          onSubmit={(e) => {
            e.preventDefault();
            void run("check", () => apiPost(`/drift/${w.id}/checked`, { reason: reason.trim() })).then((ok) => ok && dialog.current?.close());
          }}
        >
          <h2 id="drift-found" className="pt-h2 text-fg-primary">
            What did you find?
          </h2>
          <textarea
            aria-labelledby="drift-found"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            rows={3}
            maxLength={500}
            autoFocus
            placeholder="Punch was worn, replaced it"
            className="pt-field type-body"
          />
          {!w.ended_at && !w.settled && <p className="type-body-sm text-fg-secondary">From now on, the current values count as normal.</p>}
          <Problem text={problem} />
          <div className="flex justify-end gap-3">
            <button type="button" className={btn.ghost} onClick={() => dialog.current?.close()}>
              Cancel
            </button>
            <button type="submit" className={btn.primary} disabled={!!busy || reason.trim().length < 3}>
              <Spin on={!!busy} /> Mark as checked
            </button>
          </div>
        </form>
      </dialog>
    </>
  );
}
