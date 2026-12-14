"use client";

import { ChevronDown, ClipboardPaste } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { field } from "@/features/ncr/ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ComplaintRead } from "@/lib/api/types";

/** Raise NCR step 1: paste the customer's email or message and let the AI fill the fields.
 *  Only values found word for word in the text come back (the API drops the rest), and the
 *  person checks every field before going on. */
export function ComplaintReader({ plantId, onFill }: { plantId: string; onFill: (c: ComplaintRead) => void }) {
  const [open, setOpen] = useState(true);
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
    <div className="flex flex-col gap-3 rounded-[12px] border border-ai-border bg-ai-bg p-4">
      <button type="button" onClick={() => setOpen((o) => !o)} aria-expanded={open} className="flex items-center gap-2 text-left">
        <ClipboardPaste aria-hidden size={18} className="text-ai-fg" />
        <span className="flex-1 type-body font-medium text-ai-fg">Paste the complaint and let AI fill this in</span>
        <ChevronDown aria-hidden size={16} className={`text-ai-fg transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open && (
        <>
          <label htmlFor="complaint-text" className="sr-only">
            Complaint text
          </label>
          <textarea
            id="complaint-text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={5}
            maxLength={20000}
            placeholder="Paste the customer's email, portal message or report text here"
            className={`py-3 ${field}`}
          />
          <div className="flex flex-wrap items-center gap-3">
            <Button variant="ai" size="sm" onClick={read} disabled={busy || text.trim().length < 20}>
              {busy ? "Reading…" : "Fill from complaint"}
            </Button>
            <span className="type-caption text-fg-muted">Only what the text says is copied. Nothing is saved until you create the NCR.</span>
          </div>
        </>
      )}
      {note && (
        <p role="status" className={`type-body-sm ${note.tone === "ok" ? "text-ai-fg" : "text-danger-fg"}`}>
          {note.text}
        </p>
      )}
    </div>
  );
}
