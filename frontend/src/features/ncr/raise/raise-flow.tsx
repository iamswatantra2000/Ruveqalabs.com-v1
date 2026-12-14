"use client";

import { ArrowLeft, ArrowRight, Check, CircleCheck, Database, FileSpreadsheet, LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState } from "react";

import { ComplaintReader } from "./complaint-reader";
import { InlineImport } from "./inline-import";
import { useHydrated } from "@/features/docs/components/use-hydrated";
import { DEFECTS, day, dayRange, dayTime, field, ghost, num, primary, secondary, splitSerials } from "@/features/ncr/ui";
import { apiGetClient, apiPost } from "@/lib/api/client";
import { ApiError, type DataHealth, type DefectRejects, type Ncr, type PlantHealth, type SerialCheck } from "@/lib/api/types";

export type RaisePlant = { id: string; code: string; name: string; canImport: boolean };

const STEPS = ["Complaint", "Plant data", "Affected parts", "Review"] as const;
type StepIndex = 0 | 1 | 2 | 3;
const STORE = "rq.raise-ncr.v1";
const STALE_MS = 2 * 86_400_000;

type Form = {
  plantId: string;
  customer: string;
  complaint: string;
  part: string;
  defect: string;
  description: string;
  serialText: string;
  /** The import added in step 2, so step 3 offers that file's rejects. */
  importId?: string;
  importFile?: string;
  /** Rejects key the person already answered (used or dismissed), so the offer isn't repeated. */
  rejectsAnswered?: string;
};

type Rejects = { state: "idle"; key?: undefined } | { state: "done"; key: string; result: DefectRejects } | { state: "failed"; key: string };

type Check = { state: "idle" } | { state: "checking" } | { state: "done"; key: string; result: SerialCheck } | { state: "failed" };

function freshness(h: PlantHealth | undefined): "missing" | "stale" | "fresh" {
  if (!h?.last_at) return "missing";
  return Date.now() - new Date(h.last_at).getTime() > STALE_MS ? "stale" : "fresh";
}

/** Raise an NCR as a guided flow (ADR-013): Complaint → Plant data → Affected parts → Review.
 *  MES data is checked, and imported if needed, inside the flow, never on another page. One
 *  step on screen at a time (Hick), the tracker shows where the person is, finished steps can be
 *  reopened, and the answers survive a refresh (sessionStorage) until the NCR is created. */
export function RaiseFlow(props: { plants: RaisePlant[]; health: PlantHealth[]; maxMb: number }) {
  // The saved answers live in sessionStorage, so the flow renders after hydration only.
  return useHydrated() ? <Flow {...props} /> : <div aria-busy className="h-[420px] max-w-[880px] app-card" />;
}

type Saved = { form: Form; step: StepIndex; reached: StepIndex };

function restore(plants: RaisePlant[]): Saved | null {
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORE) ?? "null") as Saved | null;
    return saved && plants.some((p) => p.id === saved.form.plantId) ? saved : null;
  } catch {
    return null; // a broken entry is ignored
  }
}

function Flow({ plants, health: initialHealth, maxMb }: { plants: RaisePlant[]; health: PlantHealth[]; maxMb: number }) {
  const id = useId();
  const [saved] = useState(() => restore(plants));
  const router = useRouter();
  const heading = useRef<HTMLHeadingElement>(null);
  const [step, setStep] = useState<StepIndex>(saved?.step ?? 0);
  const [reached, setReached] = useState<StepIndex>(saved?.reached ?? 0);
  const [form, setForm] = useState<Form>(saved?.form ?? {
    plantId: plants[0]?.id ?? "",
    customer: "",
    complaint: "",
    part: "",
    defect: DEFECTS[0].code,
    description: "",
    serialText: "",
  });
  const [health, setHealth] = useState(initialHealth);
  const [importOpen, setImportOpen] = useState(false);
  const [importBusy, setImportBusy] = useState(false);
  const [rejects, setRejects] = useState<Rejects>({ state: "idle" });
  const [picked, setPicked] = useState<Set<string>>(new Set());
  const [check, setCheck] = useState<Check>({ state: "idle" });
  const [sending, setSending] = useState<"investigate" | "draft" | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  // Save on every change, so a refresh keeps the answers.
  useEffect(() => {
    sessionStorage.setItem(STORE, JSON.stringify({ form, step, reached }));
  }, [form, step, reached]);

  const set = <K extends keyof Form>(k: K) => (v: Form[K]) => setForm((f) => ({ ...f, [k]: v }));
  const plant = plants.find((p) => p.id === form.plantId) ?? plants[0];
  const plantHealth = health.find((h) => h.plant_id === form.plantId);
  const fresh = freshness(plantHealth);

  // Serial check against the plant's MES data, 400 ms after typing stops.
  const serials = splitSerials(form.serialText);
  const key = `${form.plantId}|${serials.join(",")}|${plantHealth?.last_at ?? ""}`;
  useEffect(() => {
    const [plantId, list] = [key.split("|")[0], key.split("|")[1]?.split(",").filter(Boolean) ?? []];
    if (list.length === 0) return;
    let live = true;
    const timer = setTimeout(async () => {
      setCheck({ state: "checking" });
      try {
        const result = await apiPost<SerialCheck>("/ncrs/serial-check", { plant_id: plantId, serials: list });
        if (live) setCheck({ state: "done", key, result });
      } catch {
        if (live) setCheck({ state: "failed" });
      }
    }, 400);
    return () => {
      live = false;
      clearTimeout(timer);
    };
  }, [key]);
  const current = check.state === "done" && check.key === key ? check.result : null;

  // The parts the plant itself rejected for this defect, from the file added in step 2 (or the
  // newest MES data): offered on step 3, ticked, for the person to confirm (ADR-013 follow-up).
  const rejectsKey = `${form.plantId}|${form.defect}|${form.importId ?? ""}|${plantHealth?.last_at ?? ""}`;
  const wantRejects = step === 2 && fresh !== "missing" && form.rejectsAnswered !== rejectsKey;
  useEffect(() => {
    if (!wantRejects) return;
    const [plantId, defectCode, importId] = rejectsKey.split("|");
    let live = true;
    apiPost<DefectRejects>("/ncrs/defect-rejects", { plant_id: plantId, defect_code: defectCode, import_id: importId || null })
      .then((result) => {
        if (!live) return;
        setRejects({ state: "done", key: rejectsKey, result });
        setPicked(new Set(result.rejects.map((r) => r.serial_no)));
      })
      .catch(() => live && setRejects({ state: "failed", key: rejectsKey }));
    return () => {
      live = false;
    };
  }, [wantRejects, rejectsKey]);
  const offer = wantRejects && rejects.state === "done" && rejects.key === rejectsKey && rejects.result.total > 0 ? rejects.result : null;

  function applyRejects(serialNos: string[]) {
    setForm((f) => ({
      ...f,
      rejectsAnswered: rejectsKey,
      serialText: [...new Set([...splitSerials(f.serialText), ...serialNos])].join("\n"),
    }));
  }
  const unknown = current?.unknown ?? [];
  const suggestedPart = current?.part_nos.length === 1 ? current.part_nos[0] : undefined;
  const partsOk = serials.length > 0 && current !== null && unknown.length === 0 && current.lines.length === 1;

  const canLeave: Record<StepIndex, boolean> = { 0: true, 1: fresh !== "missing" && !importBusy, 2: partsOk, 3: true };

  function go(to: StepIndex) {
    setStep(to);
    setReached((r) => (to > r ? to : r));
    setProblem(null);
  }
  // Move focus to the new step's heading when the step changes (not on first load, where the
  // first field has it), so screen readers and keyboards start at the top of the step.
  const shown = useRef(step);
  useEffect(() => {
    if (shown.current !== step) heading.current?.focus();
    shown.current = step;
  }, [step]);

  async function refreshHealth() {
    try {
      setHealth((await apiGetClient<DataHealth>("/imports/health")).plants);
    } catch {
      /* keep the old figures; the serial check still runs */
    }
  }

  async function submit(investigate: boolean) {
    setSending(investigate ? "investigate" : "draft");
    setProblem(null);
    const partNo = form.part.trim() || suggestedPart || "";
    const adjective = DEFECTS.find((d) => d.code === form.defect)?.adjective ?? "Defective";
    try {
      const ncr = await apiPost<Ncr>("/ncrs", {
        plant_id: form.plantId,
        title: partNo ? `${adjective} ${partNo}` : form.complaint.trim() || `${adjective} parts`,
        customer: form.customer.trim() || null,
        complaint_ref: form.complaint.trim() || null,
        part_no: partNo || null,
        defect_code: form.defect,
        description: form.description.trim() || null,
        serials,
        investigate,
      });
      sessionStorage.removeItem(STORE);
      router.push(`/ncrs/${ncr.id}`);
    } catch (err) {
      setSending(null);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }

  const label = "type-label text-fg-secondary";
  const defect = DEFECTS.find((d) => d.code === form.defect);

  return (
    <div className="flex max-w-[880px] flex-col gap-8">
      <Tracker step={step} reached={reached} onPick={go} />

      <section aria-labelledby={`${id}-h`} className="app-card flex flex-col gap-6 p-8">
        <div className="flex flex-col gap-1.5">
          <p className="type-label text-accent-fg">
            Step {step + 1} of {STEPS.length}
          </p>
          <h2 ref={heading} tabIndex={-1} id={`${id}-h`} className="font-display text-[22px] leading-7 font-semibold tracking-[-0.01em] text-fg-primary outline-none">
            {["What did the customer report?", "Is the plant's MES data up to date?", "Which parts are affected?", "Check and create"][step]}
          </h2>
          <p className="type-body text-fg-secondary">
            {
              [
                "The basics from the complaint. You can change any of it later.",
                "The investigation traces parts through this data. Add the latest export if it's missing or old.",
                "Paste the serials from the complaint. Each one is looked up in the plant data.",
                "This is what the NCR will say. Creating it starts the investigation.",
              ][step]
            }
          </p>
        </div>

        {problem && (
          <p role="alert" className="flex items-start gap-2.5 rounded-[12px] border border-danger-border bg-danger-bg px-4 py-3 type-body-sm text-danger-fg">
            <OctagonX aria-hidden size={18} strokeWidth={1.5} className="mt-px shrink-0" />
            {problem}
          </p>
        )}

        {step === 0 && (
          <ComplaintReader
            plantId={form.plantId}
            onFill={(c) =>
              setForm((f) => ({
                ...f,
                customer: c.customer || f.customer,
                complaint: c.complaint_ref || f.complaint,
                part: c.part_no || f.part,
                defect: c.defect_code || f.defect,
                description: c.description || f.description,
                serialText: c.serials.length ? c.serials.join("\n") : f.serialText,
              }))
            }
          />
        )}
        {step === 0 && (
          <div className="grid gap-5 sm:grid-cols-2">
            <Text id={`${id}-c`} label="Customer" value={form.customer} onChange={set("customer")} placeholder="OEM-A" autoFocus />
            <Text id={`${id}-r`} label="Complaint reference" value={form.complaint} onChange={set("complaint")} placeholder="CC-2026-118" mono />
            <div className="flex flex-col gap-2">
              <label htmlFor={`${id}-d`} className={label}>
                Defect
              </label>
              <select id={`${id}-d`} value={form.defect} onChange={(e) => set("defect")(e.target.value)} className={`h-12 ${field}`}>
                {DEFECTS.map((d) => (
                  <option key={d.code} value={d.code}>
                    {d.name} ({d.code})
                  </option>
                ))}
              </select>
            </div>
            {plants.length > 1 ? (
              <div className="flex flex-col gap-2">
                <label htmlFor={`${id}-pl`} className={label}>
                  Plant
                </label>
                <select id={`${id}-pl`} value={form.plantId} onChange={(e) => set("plantId")(e.target.value)} className={`h-12 ${field}`}>
                  {plants.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name} ({p.code})
                    </option>
                  ))}
                </select>
              </div>
            ) : (
              <div />
            )}
            <div className="flex flex-col gap-2 sm:col-span-2">
              <label htmlFor={`${id}-x`} className={label}>
                What did the customer see? <span className="font-normal text-fg-muted">(optional)</span>
              </label>
              <textarea id={`${id}-x`} value={form.description} rows={3} maxLength={4000} placeholder="Hairline cracks at the bend, found at incoming inspection" onChange={(e) => set("description")(e.target.value)} className={`py-3 ${field}`} />
            </div>
          </div>
        )}

        {step === 1 && plant && (
          <div className="flex flex-col gap-5">
            <DataStatus plantName={plant.name} health={plantHealth} fresh={fresh} />
            {plant.canImport ? (
              importOpen || fresh === "missing" ? (
                <InlineImport
                  plantId={plant.id}
                  maxMb={maxMb}
                  autoAdd
                  onBusy={setImportBusy}
                  onLoaded={(job) => {
                    setForm((f) => ({ ...f, importId: job.id, importFile: job.file_name }));
                    void refreshHealth();
                  }}
                />
              ) : (
                <button type="button" className={`${secondary} self-start`} onClick={() => setImportOpen(true)}>
                  <Database aria-hidden size={16} strokeWidth={1.75} /> Add a newer export
                </button>
              )
            ) : (
              fresh !== "fresh" && (
                <p className="flex items-start gap-2.5 rounded-[12px] border border-warning-border bg-warning-bg px-4 py-3 type-body-sm text-warning-fg">
                  <TriangleAlert aria-hidden size={18} strokeWidth={1.5} className="mt-px shrink-0" />
                  Your role can&apos;t add MES data. Ask a quality engineer to add the latest export, or save this NCR as a draft and come back.
                </p>
              )
            )}
          </div>
        )}

        {step === 2 && offer && defect && (
          <RejectsOffer
            offer={offer}
            defect={`${defect.name} (${defect.code})`}
            file={form.importId && form.importId === offer.import_id ? form.importFile : undefined}
            picked={picked}
            onToggle={(serial) =>
              setPicked((p) => {
                const next = new Set(p);
                if (next.has(serial)) next.delete(serial);
                else next.add(serial);
                return next;
              })
            }
            onUse={() => applyRejects(offer.rejects.map((r) => r.serial_no).filter((sn) => picked.has(sn)))}
            onSkip={() => set("rejectsAnswered")(rejectsKey)}
          />
        )}
        {step === 2 && wantRejects && rejects.key !== rejectsKey && (
          <p className="flex items-center gap-2 type-body-sm text-fg-muted">
            <LoaderCircle aria-hidden size={15} className="animate-spin" /> Looking for {defect?.name.toLowerCase() ?? "defect"} rejects in the MES data…
          </p>
        )}

        {step === 2 && (
          <div className="flex flex-col gap-2">
            <label htmlFor={`${id}-s`} className={label}>
              Affected serials
            </label>
            <textarea
              id={`${id}-s`}
              value={form.serialText}
              rows={6}
              autoFocus
              placeholder="One per line, or separated by commas"
              aria-invalid={unknown.length ? true : undefined}
              aria-describedby={`${id}-s-status`}
              onChange={(e) => set("serialText")(e.target.value)}
              className={`py-3 font-mono type-body ${field}`}
            />
            <div id={`${id}-s-status`} aria-live="polite" className="min-h-6 type-body-sm">
              {serials.length === 0 ? (
                <span className="text-fg-muted">Needed to investigate. You can save a draft without them.</span>
              ) : check.state === "checking" || (check.state === "done" && !current) ? (
                <span className="flex items-center gap-2 text-fg-muted">
                  <LoaderCircle aria-hidden size={15} className="animate-spin" /> Looking up {num(serials.length)} serials…
                </span>
              ) : check.state === "failed" ? (
                <span className="text-danger-fg">Couldn&apos;t look up the serials. Try again.</span>
              ) : current && unknown.length > 0 ? (
                <span className="flex flex-col gap-2 text-danger-fg">
                  <span className="flex items-center gap-2">
                    <TriangleAlert aria-hidden size={15} className="shrink-0" />
                    {num(unknown.length)} of {num(serials.length)} aren&apos;t in {plant?.name}&apos;s data yet: <span className="font-mono">{unknown.join(", ")}</span>
                  </span>
                  <span className="text-fg-secondary">
                    Correct them, or if they were made after{" "}
                    {plantHealth?.last_at ? day(plantHealth.last_at) : "the last export"}, add a newer export.{" "}
                    {plant?.canImport && (
                      <button
                        type="button"
                        className="font-semibold text-accent-fg underline-offset-2 hover:underline"
                        onClick={() => {
                          setImportOpen(true);
                          go(1);
                        }}
                      >
                        Add MES data
                      </button>
                    )}
                  </span>
                </span>
              ) : current && current.lines.length > 1 ? (
                <span className="text-danger-fg">These serials come from lines {current.lines.join(", ")}. Raise one NCR per line.</span>
              ) : current ? (
                <span className="flex items-center gap-2 text-success-fg">
                  <CircleCheck aria-hidden size={15} className="shrink-0" />
                  All {num(current.found.length)} found · {current.lines[0]}
                  {suggestedPart ? ` · ${suggestedPart}` : ""}
                  {current.first_at && current.last_at ? ` · made ${dayRange(current.first_at, current.last_at)}` : ""}
                </span>
              ) : null}
            </div>
          </div>
        )}

        {step === 3 && (
          <dl className="grid gap-x-8 gap-y-5 sm:grid-cols-2">
            <Row k="NCR" v={`${defect?.adjective ?? "Defective"} ${form.part.trim() || suggestedPart || "parts"}`} />
            <Row k="Plant" v={plant ? `${plant.name} (${plant.code})` : "—"} />
            <Row k="Customer" v={form.customer.trim() || "—"} />
            <Row k="Complaint" v={form.complaint.trim() || "—"} mono />
            <Row k="Defect" v={defect ? `${defect.name} (${defect.code})` : form.defect} />
            <Row k="Affected parts" v={current ? `${num(current.found.length)} serials · ${current.lines[0] ?? ""}` : `${num(serials.length)} serials`} />
            {form.description.trim() && <Row k="What the customer saw" v={form.description.trim()} wide />}
          </dl>
        )}
      </section>

      <div className="flex flex-wrap items-center gap-3">
        {step > 0 ? (
          <button type="button" className={ghost} onClick={() => go((step - 1) as StepIndex)} disabled={Boolean(sending)}>
            <ArrowLeft aria-hidden size={16} strokeWidth={2} /> Back
          </button>
        ) : (
          <Link href="/ncrs" className={ghost}>
            Cancel
          </Link>
        )}
        <span className="flex-1" />
        <button type="button" className={secondary} disabled={Boolean(sending)} onClick={() => void submit(false)}>
          {sending === "draft" ? "Saving…" : "Save as draft"}
        </button>
        {step < 3 ? (
          <button type="button" className={primary} disabled={!canLeave[step]} onClick={() => go((step + 1) as StepIndex)}>
            Continue <ArrowRight aria-hidden size={16} strokeWidth={2} />
          </button>
        ) : (
          <button type="button" className={primary} disabled={!partsOk || Boolean(sending)} onClick={() => void submit(true)}>
            {sending === "investigate" && <LoaderCircle aria-hidden size={16} className="animate-spin" />}
            {sending === "investigate" ? "Creating…" : "Create and investigate"}
          </button>
        )}
      </div>
    </div>
  );
}

/** Workflow tracker: numbered steps joined by a line; done steps get a tick and can be reopened. */
function Tracker({ step, reached, onPick }: { step: StepIndex; reached: StepIndex; onPick: (s: StepIndex) => void }) {
  return (
    <ol aria-label="Steps to raise an NCR" className="flex items-center gap-3">
      {STEPS.map((name, i) => {
        const done = i < step || (i <= reached && i !== step && i < reached);
        const active = i === step;
        const open = i <= reached && !active;
        return (
          <li key={name} className="flex flex-1 items-center gap-3 last:flex-none" aria-current={active ? "step" : undefined}>
            <button
              type="button"
              disabled={!open}
              onClick={() => onPick(i as StepIndex)}
              className="flex min-h-12 items-center gap-3 rounded-[10px] pr-2 text-left duration-fast enabled:hover:bg-sunken disabled:cursor-default"
            >
              <span
                className={`flex size-8 shrink-0 items-center justify-center rounded-full border type-body-sm font-semibold ${
                  active ? "border-accent-fg bg-accent-bg text-fg-on-accent" : done ? "border-success-border bg-success-bg text-success-fg" : "border-default text-fg-muted"
                }`}
              >
                {done ? <Check aria-hidden size={16} strokeWidth={2.5} /> : i + 1}
              </span>
              <span className={`type-body-sm whitespace-nowrap ${active ? "font-semibold text-fg-primary" : done ? "text-fg-primary" : "text-fg-muted"}`}>
                {name}
                {done && <span className="sr-only"> (done)</span>}
              </span>
            </button>
            {i < STEPS.length - 1 && <span aria-hidden className={`h-px flex-1 ${i < step ? "bg-success-solid" : "bg-default"}`} />}
          </li>
        );
      })}
    </ol>
  );
}

function DataStatus({ plantName, health, fresh }: { plantName: string; health: PlantHealth | undefined; fresh: "missing" | "stale" | "fresh" }) {
  const tone =
    fresh === "fresh" ? "border-success-border bg-success-bg text-success-fg" : fresh === "stale" ? "border-warning-border bg-warning-bg text-warning-fg" : "border-danger-border bg-danger-bg text-danger-fg";
  return (
    <div className="flex items-center gap-4 rounded-[14px] border border-subtle bg-sunken px-5 py-4">
      <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-surface text-fg-secondary">
        <Database aria-hidden size={18} strokeWidth={1.75} />
      </span>
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <span className="type-body font-medium text-fg-primary">{plantName}</span>
        <span className="type-body-sm text-fg-secondary">
          {health?.last_at && health.first_at
            ? `MES data from ${dayRange(health.first_at, health.last_at)} · ${num(health.parts)} parts`
            : "No MES data yet. Add the plant's export to investigate."}
        </span>
      </div>
      <span className={`rounded-full border px-2.5 py-0.5 type-caption font-medium ${tone}`}>{fresh === "fresh" ? "Up to date" : fresh === "stale" ? "Older than 2 days" : "Missing"}</span>
    </div>
  );
}

/** The plant's own rejects for the defect, ticked: confirm them as the affected parts, untick
 *  any that don't belong, or skip and type the complaint's serials. */
function RejectsOffer({
  offer,
  defect,
  file,
  picked,
  onToggle,
  onUse,
  onSkip,
}: {
  offer: DefectRejects;
  defect: string;
  file?: string;
  picked: Set<string>;
  onToggle: (serial: string) => void;
  onUse: () => void;
  onSkip: () => void;
}) {
  const id = useId();
  const n = offer.rejects.filter((r) => picked.has(r.serial_no)).length;
  const first = offer.rejects[0]?.at;
  const last = offer.rejects.at(-1)?.at;
  return (
    <section aria-labelledby={`${id}-t`} className="flex flex-col gap-4 rounded-[14px] border border-subtle bg-accent-subtle px-5 py-4">
      <div className="flex items-start gap-3">
        <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-surface text-accent-fg">
          <FileSpreadsheet aria-hidden size={18} strokeWidth={1.75} />
        </span>
        <div className="flex min-w-0 flex-col gap-0.5">
          <h3 id={`${id}-t`} className="type-body font-semibold text-fg-primary">
            {num(offer.total)} {offer.total === 1 ? "part was" : "parts were"} rejected for {defect}
            {file ? (
              <>
                {" "}
                in <span className="font-mono">{file}</span>
              </>
            ) : (
              " in the latest MES data"
            )}
          </h3>
          <p className="type-body-sm text-fg-secondary">
            Found at the plant&apos;s own inspection{first && last ? `, ${dayRange(first, last)}` : ""}. Are these the affected parts? Untick any that aren&apos;t.
            {offer.total > offer.rejects.length ? ` The first ${num(offer.rejects.length)} are shown.` : ""}
          </p>
        </div>
      </div>
      <ul className="flex max-h-56 flex-col overflow-y-auto rounded-[10px] border border-subtle bg-surface">
        {offer.rejects.map((r) => (
          <li key={r.serial_no} className="border-b border-subtle last:border-b-0">
            <label className="flex min-h-11 cursor-pointer items-center gap-3 px-3 py-2 hover:bg-sunken">
              <input type="checkbox" checked={picked.has(r.serial_no)} onChange={() => onToggle(r.serial_no)} className="size-4 accent-accent-bg" />
              <span className="font-mono type-body-sm text-fg-primary">{r.serial_no}</span>
              <span className="flex-1" />
              <span className="type-caption text-fg-muted tnum">
                {r.line} · {r.station} · {dayTime(r.at)}
                {r.raw_value ? ` · “${r.raw_value}”` : ""}
              </span>
            </label>
          </li>
        ))}
      </ul>
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={primary} disabled={n === 0} onClick={onUse}>
          <Check aria-hidden size={16} strokeWidth={2} /> Use {n === 1 ? "this part" : `these ${num(n)} parts`}
        </button>
        <button type="button" className={ghost} onClick={onSkip}>
          Not these, I&apos;ll type the serials
        </button>
      </div>
    </section>
  );
}

function Text({ id, label, value, onChange, placeholder, mono, autoFocus }: { id: string; label: string; value: string; onChange: (v: string) => void; placeholder?: string; mono?: boolean; autoFocus?: boolean }) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="type-label text-fg-secondary">
        {label}
      </label>
      <input id={id} value={value} maxLength={120} placeholder={placeholder} autoFocus={autoFocus} onChange={(e) => onChange(e.target.value)} className={`h-12 ${mono ? "font-mono" : ""} ${field}`} />
    </div>
  );
}

function Row({ k, v, mono, wide }: { k: string; v: string; mono?: boolean; wide?: boolean }) {
  return (
    <div className={`flex flex-col gap-1 ${wide ? "sm:col-span-2" : ""}`}>
      <dt className="type-label text-fg-muted">{k}</dt>
      <dd className={`type-body text-fg-primary ${mono ? "font-mono" : ""}`}>{v}</dd>
    </div>
  );
}
