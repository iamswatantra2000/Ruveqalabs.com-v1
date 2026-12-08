"use client";

import { CircleCheck, LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState } from "react";

import { DEFECTS, dayRange, field, ghost, num, primary, secondary, splitSerials } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type Ncr, type SerialCheck } from "@/lib/api/types";

export type RaisePlant = { id: string; code: string; name: string };

type Check = { state: "idle" } | { state: "checking" } | { state: "done"; serials: string[]; result: SerialCheck } | { state: "failed" };

/** S09 New NCR (Figma 6:290; unknown serials 13:1364). Pasted serials are checked against the
 *  plant's MES data as you type; "Create and investigate" stays disabled while any is unknown. */
export function NewNcrForm({ plants }: { plants: RaisePlant[] }) {
  const id = useId();
  const router = useRouter();
  const first = useRef<HTMLInputElement>(null);
  const [plantId, setPlantId] = useState(plants[0]?.id ?? "");
  const [customer, setCustomer] = useState("");
  const [complaint, setComplaint] = useState("");
  const [part, setPart] = useState("");
  const [defect, setDefect] = useState<string>(DEFECTS[0].code);
  const [serialText, setSerialText] = useState("");
  const [description, setDescription] = useState("");
  const [check, setCheck] = useState<Check>({ state: "idle" });
  const [sending, setSending] = useState<"investigate" | "draft" | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  const serials = splitSerials(serialText);
  const key = `${plantId}|${serials.join(",")}`;

  useEffect(() => first.current?.focus(), []);

  // Check the pasted serials 400 ms after typing stops.
  useEffect(() => {
    const list = key.split("|")[1]?.split(",").filter(Boolean) ?? [];
    if (list.length === 0) return;
    let live = true;
    const timer = setTimeout(async () => {
      setCheck({ state: "checking" });
      try {
        const result = await apiPost<SerialCheck>("/ncrs/serial-check", { plant_id: key.split("|")[0], serials: list });
        if (live) setCheck({ state: "done", serials: list, result });
      } catch {
        if (live) setCheck({ state: "failed" });
      }
    }, 400);
    return () => {
      live = false;
      clearTimeout(timer);
    };
  }, [key]);

  const current = check.state === "done" && check.serials.join(",") === serials.join(",") ? check.result : null;
  const unknown = current?.unknown ?? [];
  const suggestedPart = current?.part_nos.length === 1 ? current.part_nos[0] : undefined;
  const canInvestigate = serials.length > 0 && current !== null && unknown.length === 0 && (current.lines.length ?? 0) === 1 && !sending;

  async function submit(investigate: boolean) {
    setSending(investigate ? "investigate" : "draft");
    setProblem(null);
    const partNo = part.trim() || suggestedPart || "";
    const adjective = DEFECTS.find((d) => d.code === defect)?.adjective ?? "Defective";
    const title = partNo ? `${adjective} ${partNo}` : complaint.trim() || `${adjective} parts`;
    try {
      const ncr = await apiPost<Ncr>("/ncrs", {
        plant_id: plantId,
        title,
        customer: customer.trim() || null,
        complaint_ref: complaint.trim() || null,
        part_no: partNo || null,
        defect_code: defect,
        description: description.trim() || null,
        serials,
        investigate,
      });
      router.push(`/ncrs/${ncr.id}`);
    } catch (err) {
      setSending(null);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }

  const label = "type-label text-fg-secondary";
  return (
    <form
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        if (canInvestigate) void submit(true);
      }}
      aria-labelledby={`${id}-h`}
      className="flex max-w-3xl flex-col gap-4 rounded-card border border-subtle bg-surface p-5"
    >
      <h2 id={`${id}-h`} className="sr-only">
        NCR details
      </h2>
      {problem && (
        <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          {problem}
        </p>
      )}
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-c`} className={label}>
            Customer
          </label>
          <input ref={first} id={`${id}-c`} value={customer} maxLength={120} placeholder="OEM-A" onChange={(e) => setCustomer(e.target.value)} className={`h-control-md ${field}`} />
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-r`} className={label}>
            Complaint reference
          </label>
          <input id={`${id}-r`} value={complaint} maxLength={120} placeholder="CC-2026-118" onChange={(e) => setComplaint(e.target.value)} className={`h-control-md font-mono ${field}`} />
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-p`} className={label}>
            Part
          </label>
          <input
            id={`${id}-p`}
            value={part}
            maxLength={120}
            placeholder={suggestedPart ? `${suggestedPart} (from the serials)` : "BRK-220"}
            onChange={(e) => setPart(e.target.value)}
            className={`h-control-md font-mono ${field}`}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-d`} className={label}>
            Defect
          </label>
          <select id={`${id}-d`} value={defect} onChange={(e) => setDefect(e.target.value)} className={`h-control-md ${field}`}>
            {DEFECTS.map((d) => (
              <option key={d.code} value={d.code}>
                {d.code} · {d.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor={`${id}-s`} className={label}>
          Affected serials
        </label>
        <textarea
          id={`${id}-s`}
          value={serialText}
          rows={4}
          placeholder="Paste serials from the complaint: one per line, or separated by commas"
          aria-invalid={unknown.length ? true : undefined}
          aria-describedby={`${id}-s-status`}
          onChange={(e) => setSerialText(e.target.value)}
          className={`py-2 font-mono type-body-sm ${field}`}
        />
        <div id={`${id}-s-status`} aria-live="polite" className="min-h-5 type-caption">
          {serials.length === 0 ? (
            <span className="text-fg-muted">Needed to investigate. A draft can be saved without them.</span>
          ) : check.state === "checking" || (check.state === "done" && !current) ? (
            <span className="flex items-center gap-1.5 text-fg-muted">
              <LoaderCircle aria-hidden size={14} className="animate-spin" /> Checking {num(serials.length)} serials in your data…
            </span>
          ) : check.state === "failed" ? (
            <span className="text-danger-fg">Couldn&apos;t check the serials. Try again.</span>
          ) : current && unknown.length > 0 ? (
            <span className="flex flex-col gap-1 text-danger-fg">
              <span className="flex items-center gap-1.5">
                <TriangleAlert aria-hidden size={14} className="shrink-0" />
                {num(unknown.length)} of {num(serials.length)} not found in this plant&apos;s data. Remove or correct {unknown.length === 1 ? "it" : "them"} to investigate.
              </span>
              <span className="font-mono">{unknown.join(", ")}</span>
            </span>
          ) : current && current.lines.length > 1 ? (
            <span className="text-danger-fg">These serials come from lines {current.lines.join(", ")}. Raise one NCR per line.</span>
          ) : current ? (
            <span className="flex items-center gap-1.5 text-success-fg">
              <CircleCheck aria-hidden size={14} className="shrink-0" />
              All {num(current.found.length)} serials found in your data · {current.lines[0]}
              {current.first_at && current.last_at ? ` · ${dayRange(current.first_at, current.last_at)}` : ""}
            </span>
          ) : null}
        </div>
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor={`${id}-x`} className={label}>
          What did the customer see? <span className="font-normal text-fg-muted">(optional)</span>
        </label>
        <textarea id={`${id}-x`} value={description} rows={2} maxLength={4000} placeholder="Hairline cracks at the bend, found at incoming inspection" onChange={(e) => setDescription(e.target.value)} className={`py-2 ${field}`} />
      </div>

      {plants.length > 1 && (
        <div className="flex max-w-xs flex-col gap-1.5">
          <label htmlFor={`${id}-pl`} className={label}>
            Plant
          </label>
          <select id={`${id}-pl`} value={plantId} onChange={(e) => setPlantId(e.target.value)} className={`h-control-md ${field}`}>
            {plants.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.code})
              </option>
            ))}
          </select>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-2 pt-1">
        <button type="submit" disabled={!canInvestigate} className={primary}>
          {sending === "investigate" && <LoaderCircle aria-hidden size={16} className="animate-spin" />}
          {sending === "investigate" ? "Creating…" : "Create and investigate"}
        </button>
        <button type="button" disabled={Boolean(sending)} onClick={() => void submit(false)} className={secondary}>
          {sending === "draft" ? "Saving…" : "Save as draft"}
        </button>
        <Link href="/ncrs" className={ghost}>
          Cancel
        </Link>
      </div>
    </form>
  );
}
