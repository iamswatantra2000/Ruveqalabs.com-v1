"use client";

import { useState } from "react";

import { btn, Card, Spin, Tag } from "@/features/ncr/flow-ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ComplaintRead } from "@/lib/api/types";

/** Raise NCR step 1: paste the customer's email or message and let the AI fill the fields.
 *  Only values found word for word in the text come back (the API drops the rest), and the
 *  person checks every field before going on. */
export function ComplaintReader({ plantId, onFill }: { plantId: string; onFill: (c: ComplaintRead) => void }) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<{ tone: "ok" | "bad"; text: string } | null>(null);

  async function read() {
    setBusy(true);
    setNote(null);
    try {
      const c = await apiPost<ComplaintRead>("/ncrs/read-complaint", { plant_id: plantId, text });
      onFill(c);
      const found = [c.customer, c.complaint_ref, c.part_no, c.defect_code, c.description].filter(Boolean).length;
      setNote({
        tone: "ok",
        text: `Filled ${found} field${found === 1 ? "" : "s"}${c.serials.length ? ` and ${c.serials.length} serial${c.serials.length === 1 ? "" : "s"} for step 3` : ""}. Check them before you go on.`,
      });
      setOpen(false);
    } catch (e) {
      setNote({ tone: "bad", text: e instanceof ApiError ? e.message : "Couldn't read the complaint. Fill the fields yourself." });
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card ai>
      <div>
        <Tag tone="ai">AI</Tag>
      </div>
      <h2 className="fl-h3 text-fg-primary">Paste the email instead</h2>
      <p className="type-body-sm text-fg-secondary">The AI copies the customer, part, defect and serials out of it. You check every field before you continue.</p>
      {open ? (
        <>
          <label htmlFor="complaint-text" className="sr-only">
            Complaint text
          </label>
          <textarea
            id="complaint-text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={7}
            maxLength={20000}
            autoFocus
            placeholder="The customer's email, portal message or report"
            className="pt-field type-body-sm"
          />
          <div className="flex flex-wrap gap-2">
            <button type="button" className={btn.primarySm} onClick={read} disabled={busy || text.trim().length < 20}>
              <Spin on={busy} />
              {busy ? "Reading…" : "Fill the fields"}
            </button>
            <button type="button" className={btn.ghostSm} onClick={() => setOpen(false)} disabled={busy}>
              Cancel
            </button>
          </div>
        </>
      ) : (
        <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setOpen(true)}>
          Paste the complaint
        </button>
      )}
      {note && (
        <p role="status" className={`type-body-sm ${note.tone === "ok" ? "text-ai-fg" : "text-danger-fg"}`}>
          {note.text}
        </p>
      )}
    </Card>
  );
}
