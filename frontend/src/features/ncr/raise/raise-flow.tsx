"use client";

import { ArrowRight, CircleCheck, Database, ListChecks, MessageSquareText, ScanLine } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState } from "react";

import { dueDay } from "@/features/eightd/report-parts";
import { Loader } from "@/features/portal/loader";
import { ComplaintReader } from "./complaint-reader";
import { DefectField } from "./defect-field";
import { InlineImport } from "./inline-import";
import { useHydrated } from "@/features/docs/components/use-hydrated";
import { emptyLot, filled, type LotRow, LotRows, lotsReady, total } from "@/features/ncr/by-hand";
import { btn, Card, Cols, FlowHeader, Note, Problem, Source, Spin, StepBar, Tag } from "@/features/ncr/flow-ui";
import { day, dayRange, dayTime, num, splitSerials } from "@/features/ncr/ui";
import { apiGetClient, apiPost, apiPut } from "@/lib/api/client";
import { ApiError, type DataHealth, type DefectChoice, type DefectRejects, type Ncr, type NcrDetail, type PlantHealth, type SerialCheck, type UnitKind } from "@/lib/api/types";

export type RaisePlant = { id: string; code: string; name: string; canImport: boolean; defects: DefectChoice[] };

const STEPS = ["Complaint", "Plant data", "Affected parts", "Check"] as const;
type StepIndex = 0 | 1 | 2 | 3;
const STORE = "rq.raise-ncr.v1";
const STALE_MS = 2 * 86_400_000;

type Form = {
  plantId: string;
  customer: string;
  complaint: string;
  /** When the customer wants the 8D; missing in answers saved by an older build. */
  due?: string;
  part: string;
  defect: string;
  description: string;
  serialText: string;
  /** The import added in step 2, so step 3 offers that file's rejects. */
  importId?: string;
  importFile?: string;
  /** Rejects key the person already answered (used or dismissed), so the offer isn't repeated. */
  rejectsAnswered?: string;
  /** No plant data: the person types the lots or serials (ADR-014). */
  byHand?: boolean;
  unitKind?: UnitKind;
  lots?: LotRow[];
  /** Lots found in the plant data: how many pieces came back from each, if the person knows. */
  back?: Record<string, string>;
};

/** " · Line 3", or nothing when the plant's files name no line (mesdata NO_LINE). */
const lineNote = (c: SerialCheck) => (c.lines[0] && c.lines[0] !== "Not given" ? ` · ${c.lines[0]}` : "");

type Rejects = { state: "idle"; key?: undefined } | { state: "done"; key: string; result: DefectRejects } | { state: "failed"; key: string };

type Check = { state: "idle" } | { state: "checking" } | { state: "done"; key: string; result: SerialCheck } | { state: "failed" };

function freshness(h: PlantHealth | undefined): "missing" | "stale" | "fresh" {
  if (!h?.last_at) return "missing";
  return Date.now() - new Date(h.last_at).getTime() > STALE_MS ? "stale" : "fresh";
}

/** Raise an NCR as a guided flow (ADR-013): Complaint → Plant data → Affected parts → Review.
 *  MES data is checked, and imported if needed, inside the flow, never on another page. One
 *  step on screen at a time (Hick), the tracker shows where the person is, finished steps can be
 *  reopened, and the answers survive a refresh (sessionStorage) until the NCR is created.
 *  With `ncr` the same flow finishes a draft, or corrects an NCR that isn't contained yet. */
type Props = { plants: RaisePlant[]; health: PlantHealth[]; maxMb: number; ncr?: NcrDetail; drift?: FromDrift };

/** A drift warning this NCR starts from: it fills in what is known, and is checked off after. */
export type FromDrift = { id: string; plantId: string; title: string; part: string; description: string; serials: string[] };

export function RaiseFlow(props: Props) {
  // The saved answers live in sessionStorage, so the flow renders after hydration only.
  return useHydrated() ? <Flow {...props} /> : (
    <div className="qi-card grid min-h-[420px] place-items-center">
      <Loader />
    </div>
  );
}

type Saved = { form: Form; step: StepIndex; reached: StepIndex };

/** Answers are kept per warning, so they never mix with an NCR someone else left half done. */
const storeFor = (drift?: FromDrift) => (drift ? `${STORE}.${drift.id}` : STORE);

function restore(plants: RaisePlant[], drift?: FromDrift): Saved | null {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storeFor(drift)) ?? "null") as Saved | null;
    return saved && plants.some((p) => p.id === saved.form.plantId) ? saved : null;
  } catch {
    return null; // a broken entry is ignored
  }
}

function fromNcr(ncr: NcrDetail): Saved {
  return {
    form: {
      plantId: ncr.plant_id,
      customer: ncr.customer ?? "",
      complaint: ncr.complaint_ref ?? "",
      due: ncr.due_on ?? "",
      part: ncr.part_no ?? "",
      defect: ncr.defect_code ?? "",
      description: ncr.description ?? "",
      serialText: ncr.by_hand && ncr.unit_kind === "lot" ? "" : ncr.serials.join("\n"),
      back: Object.fromEntries(ncr.units.filter((u) => u.pieces).map((u) => [u.number, String(u.pieces)])),
      byHand: ncr.by_hand,
      unitKind: ncr.by_hand ? ncr.unit_kind : undefined,
      lots: ncr.by_hand && ncr.unit_kind === "lot" ? ncr.units.map((u) => ({ number: u.number, pieces: u.pieces ? String(u.pieces) : "" })) : undefined,
    },
    // A draft starts at the top; a running NCR opens on its serials, the usual thing to fix.
    step: ncr.status === "draft" ? 0 : 2,
    reached: 3,
  };
}

function Flow({ plants, health: initialHealth, maxMb, ncr: existing, drift }: Props) {
  const id = useId();
  // An existing NCR always opens as the server has it, so an old tab can't bring back old answers.
  const [saved] = useState(() => (existing ? fromNcr(existing) : restore(plants, drift)));
  const running = existing !== undefined && existing.status !== "draft";
  const router = useRouter();
  const heading = useRef<HTMLHeadingElement>(null);
  const [step, setStep] = useState<StepIndex>(saved?.step ?? 0);
  const [reached, setReached] = useState<StepIndex>(saved?.reached ?? 0);
  const [form, setForm] = useState<Form>(saved?.form ?? {
    plantId: drift?.plantId ?? plants[0]?.id ?? "",
    customer: "",
    complaint: "",
    part: drift?.part ?? "",
    defect: "",
    description: drift?.description ?? "",
    serialText: drift?.serials.join("\n") ?? "",
  });
  const [health, setHealth] = useState(initialHealth);
  const [newer, setNewer] = useState<Record<string, DefectChoice[]>>({}); // codes a file just brought in
  const [importOpen, setImportOpen] = useState(false);
  const [importBusy, setImportBusy] = useState(false);
  const [rejects, setRejects] = useState<Rejects>({ state: "idle" });
  const [picked, setPicked] = useState<Set<string>>(new Set());
  const [check, setCheck] = useState<Check>({ state: "idle" });
  const [sending, setSending] = useState<"investigate" | "draft" | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const defect = (newer[form.plantId] ?? plants.find((p) => p.id === form.plantId)?.defects ?? []).find((d) => d.code === form.defect);
  // Save on every change, so a refresh keeps the answers.
  const isNew = existing === undefined;
  const store = storeFor(drift);
  useEffect(() => {
    if (isNew) sessionStorage.setItem(store, JSON.stringify({ form, step, reached }));
  }, [isNew, store, form, step, reached]);

  const set = <K extends keyof Form>(k: K) => (v: Form[K]) => setForm((f) => ({ ...f, [k]: v }));
  const plant = plants.find((p) => p.id === form.plantId) ?? plants[0];
  const defects = newer[form.plantId] ?? plant?.defects ?? [];
  const plantHealth = health.find((h) => h.plant_id === form.plantId);
  const tz = plantHealth?.time_zone ?? "UTC"; // times only come from plant data, so health is there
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
  const wantRejects = step === 2 && !form.byHand && fresh !== "missing" && form.rejectsAnswered !== rejectsKey;
  useEffect(() => {
    if (!wantRejects || !rejectsKey.split("|")[1]) return; // no defect chosen: nothing to offer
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
  const unitKind: UnitKind = form.unitKind ?? (serials.length ? "serial" : "lot");
  const lots = form.lots?.length ? form.lots : [emptyLot];
  // Typed serials that an export turns out to hold are plant data after all.
  const typed = Boolean(form.byHand) && !(unitKind === "serial" && current !== null && serials.length > 0 && unknown.length === 0);
  const typedOk = unitKind === "lot" ? lotsReady(lots) : serials.length > 0;
  const word = current?.unit_kind === "lot" ? "lot" : "serial"; // what the plant data calls them
  const partsOk = typed ? typedOk : serials.length > 0 && current !== null && unknown.length === 0 && current.lines.length === 1;

  const canLeave: Record<StepIndex, boolean> = { 0: true, 1: (fresh !== "missing" || typed) && !importBusy, 2: partsOk, 3: true };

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
      const { items } = await apiGetClient<{ items: DefectChoice[] }>(`/plants/${form.plantId}/defects`);
      setNewer((n) => ({ ...n, [form.plantId]: items }));
    } catch {
      /* keep the old figures; the serial check still runs */
    }
  }

  const defectLabel = (defect?.name ?? form.defect).trim();
  /** "Crack on BRK-220", in the plant's own words. */
  const titleFor = (partNo: string) => {
    if (!defectLabel && drift) return drift.title;
    const what = defectLabel || "Defect";
    return partNo ? `${what} on ${partNo}` : form.complaint.trim() || what;
  };

  async function submit(investigate: boolean) {
    setSending(investigate ? "investigate" : "draft");
    setProblem(null);
    const partNo = form.part.trim() || suggestedPart || "";
    // Keep the title the NCR already has unless what it names has changed.
    const sameTitle = existing && (existing.defect_code ?? "") === form.defect && (existing.part_no ?? "") === partNo;
    try {
      const body = {
        title: sameTitle ? existing.title : titleFor(partNo),
        customer: form.customer.trim() || null,
        complaint_ref: form.complaint.trim() || null,
        due_on: form.due || null,
        part_no: partNo || null,
        defect_code: form.defect.trim() || null,
        description: form.description.trim() || null,
        investigate,
        ...(typed && unitKind === "lot"
          ? { by_hand: true, unit_kind: "lot", lots: filled(lots).filter((r) => r.number.trim()).map((r) => ({ number: r.number, pieces: Number(r.pieces) || null })) }
          : !typed && word === "lot"
            ? { lots: serials.map((s) => ({ number: s, pieces: Number(form.back?.[s.toUpperCase()]) || null })) }
            : { by_hand: typed, serials }),
      };
      const ncr = existing ? await apiPut<Ncr>(`/ncrs/${existing.id}`, body) : await apiPost<Ncr>("/ncrs", { plant_id: form.plantId, ...body });
      if (!existing) sessionStorage.removeItem(store);
      // The NCR is made; if this fails the warning just stays open.
      if (drift) await apiPost(`/drift/${drift.id}/checked`, { reason: `Raised ${ncr.number}`, ncr_id: ncr.id }).catch(() => null);
      router.push(`/ncrs/${ncr.id}`);
    } catch (err) {
      setSending(null);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }

  const label = "type-caption text-fg-secondary";
  const [lead, rest] = existing && step === 3 ? (running ? ["Ready to save.", "The suspect range is worked out again."] : ["Ready to investigate.", "Check it once more."]) : typed && step === 2 ? ["Which parts are affected?", "Copy them from the label."] : headlineFor(step, fresh, serials.length, current);
  const back = existing ? `/ncrs/${existing.id}` : "/ncrs";
  const areaCls = "pt-field";
  // What each step holds so far, for the step bar.
  const told = [form.customer.trim(), form.complaint.trim()].filter(Boolean);
  const lotCount = filled(lots).length;
  const typedNote =
    unitKind === "lot"
      ? lotCount
        ? `${num(lotCount)} lot${lotCount === 1 ? "" : "s"}${total(lots) ? `, ${num(total(lots))} piece${total(lots) === 1 ? "" : "s"}` : ""}`
        : "Add the lot numbers"
      : serials.length
        ? `${num(serials.length)} serial${serials.length === 1 ? "" : "s"}`
        : "Add the serial numbers";
  const progress = [
    { icon: MessageSquareText, note: told.join(" · ") || "What the customer reported", progress: told.length / 2 },
    { icon: Database, note: plantHealth?.last_at ? `Up to ${day(plantHealth.last_at, tz)}` : typed ? "Entered by hand" : "No data yet", progress: plantHealth?.last_at ? 1 : 0 },
    {
      icon: ScanLine,
      note: typed ? typedNote : serials.length === 0 ? "Add the serial or lot numbers" : !current ? (check.state === "failed" ? "Couldn't check them" : "Checking…") : unknown.length ? `${num(current.found.length)} of ${num(serials.length)} found` : `${num(serials.length)} ${word}${serials.length === 1 ? "" : "s"} found`,
      progress: typed ? (typedOk ? 1 : 0) : current && serials.length ? current.found.length / serials.length : 0,
    },
    { icon: ListChecks, note: "Look it over once", progress: 0 },
  ];

  return (
    <div className="flex flex-col gap-10">
      <FlowHeader
        crumbs={existing ? [{ label: "NCRs", href: "/ncrs" }, { label: existing.number, href: back }, { label: running ? "Change" : "Finish the draft" }] : [{ label: "Raise an NCR" }]}
        eyebrow={existing ? existing.number : "Raise an NCR"}
        lead={lead}
        rest={rest}
        headingRef={heading}
      >
        {!running && (
          <button type="button" className={btn.ghost} disabled={Boolean(sending)} onClick={() => void submit(false)}>
            <Spin on={sending === "draft"} /> {sending === "draft" ? "Saving…" : existing ? "Save draft" : "Save as draft"}
          </button>
        )}
        {step === 1 && fresh === "missing" ? null : step < 3 ? (
          <button type="button" className={btn.primary} disabled={!canLeave[step]} onClick={() => go((step + 1) as StepIndex)}>
            Continue <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </button>
        ) : (
          <button type="button" className={btn.primary} disabled={!partsOk || Boolean(sending)} onClick={() => void submit(true)}>
            <Spin on={sending === "investigate"} />
            {running ? (sending ? "Saving…" : "Save changes") : existing ? (sending === "investigate" ? "Starting…" : "Investigate") : sending === "investigate" ? "Creating…" : "Create and investigate"}
          </button>
        )}
      </FlowHeader>

      <StepBar
        label="Steps to raise an NCR"
        current={step}
        shown={step}
        steps={STEPS.map((name, i) => ({ label: name, ...progress[i]!, onPick: i <= reached && i !== step ? () => go(i as StepIndex) : undefined }))}
      />

      <Problem text={problem} />

      {step === 0 && (
        <Cols
          side={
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
          }
        >
          <div className="qi-card grid gap-7 p-8 sm:grid-cols-2">
            <Text id={`${id}-c`} label="Customer" value={form.customer} onChange={set("customer")} placeholder="OEM-A" autoFocus />
            <Text id={`${id}-r`} label="Complaint reference" value={form.complaint} onChange={set("complaint")} placeholder="CC-2026-118" mono />
            <Text id={`${id}-p`} label="Part number (optional)" value={form.part} onChange={set("part")} placeholder="BRK-220" mono />
            <div className="flex flex-col gap-2">
              <label htmlFor={`${id}-d`} className={label}>
                Defect
              </label>
              <DefectField id={`${id}-d`} choices={defects} value={form.defect} onChange={set("defect")} />
            </div>
            <div className="flex flex-col gap-2">
              <label htmlFor={`${id}-due`} className={label}>
                8D due (optional)
              </label>
              <input id={`${id}-due`} type="date" value={form.due ?? ""} onChange={(e) => set("due")(e.target.value)} className="pt-field" />
            </div>
            {plants.length > 1 && (
              <div className="flex flex-col gap-2 sm:col-span-2">
                <label htmlFor={`${id}-pl`} className={label}>
                  Plant
                </label>
                <select id={`${id}-pl`} value={form.plantId} onChange={(e) => setForm((f) => ({ ...f, plantId: e.target.value, defect: "", byHand: false }))} className="pt-field">
                  {plants.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name} ({p.code})
                    </option>
                  ))}
                </select>
              </div>
            )}
            <div className="flex flex-col gap-2 sm:col-span-2">
              <label htmlFor={`${id}-x`} className={label}>
                What the customer saw (optional)
              </label>
              <textarea
                id={`${id}-x`}
                value={form.description}
                rows={4}
                maxLength={4000}
                placeholder="Hairline cracks at the bend, found at incoming inspection"
                onChange={(e) => set("description")(e.target.value)}
                className={areaCls}
              />
            </div>
          </div>
        </Cols>
      )}

      {step === 1 && plant && fresh === "missing" && (
        <div className="pt-rise pt-rise-3 grid items-start gap-6 sm:grid-cols-2">
          <section className="qi-card flex flex-col gap-3 p-8">
            <h2 className="fl-h3 text-fg-primary">Add the plant&apos;s export</h2>
            <p className="mb-2 type-body-sm text-fg-secondary">
              {plant.canImport ? "We find the suspect parts and the likely causes for you." : "Your role can't add it. Ask a quality engineer, then come back."}
            </p>
            {plant.canImport && (
              <InlineImport
                plantId={plant.id}
                maxMb={maxMb}
                autoAdd
                compact
                onBusy={setImportBusy}
                onLoaded={(job) => {
                  setForm((f) => ({ ...f, importId: job.id, importFile: job.file_name, byHand: false }));
                  void refreshHealth();
                }}
              />
            )}
          </section>
          <section className="qi-card flex flex-col items-start gap-3 p-8">
            <h2 className="fl-h3 text-fg-primary">Enter it by hand</h2>
            <p className="mb-2 type-body-sm text-fg-secondary">You add the lots and what changed. It takes a few fields.</p>
            <button
              type="button"
              className={btn.ghostSm}
              disabled={importBusy}
              onClick={() => {
                set("byHand")(true);
                go(2);
              }}
            >
              Carry on without data
            </button>
          </section>
        </div>
      )}

      {step === 1 && plant && fresh !== "missing" && (
        <div className="pt-rise pt-rise-3 flex flex-col gap-6">
          <div className="qi-card flex flex-wrap items-center gap-5 px-8 py-7">
            <span aria-hidden className={`size-2.5 rounded-full ${fresh === "fresh" ? "bg-success-solid" : fresh === "stale" ? "bg-warning-solid" : "bg-danger-solid"}`} />
            <div className="flex min-w-0 flex-1 flex-col gap-1">
              <span className="type-body font-semibold text-fg-primary">{plant.name}</span>
              <span className="type-body-sm text-fg-secondary">
                {plantHealth?.last_at && plantHealth.first_at
                  ? `MES data from ${dayRange(plantHealth.first_at, plantHealth.last_at, tz)} · ${num(plantHealth.parts)} ${plantHealth.lots ? "pieces" : "parts"}`
                  : "No MES data yet"}
              </span>
            </div>
            <Tag tone={fresh === "fresh" ? "success" : fresh === "stale" ? "warning" : "danger"}>
              {fresh === "fresh" ? "Up to date" : fresh === "stale" ? "Older than 2 days" : "Missing"}
            </Tag>
            {plant.canImport && !importOpen && (
              <button type="button" className={btn.ghostSm} onClick={() => setImportOpen(true)}>
                Add a newer export
              </button>
            )}
          </div>
          {plant.canImport && importOpen && (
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
          )}
          {!plant.canImport && fresh !== "fresh" && (
            <Note tone="warning" title="Your role can't add MES data">
              Ask a quality engineer to add the latest export, or save this NCR as a draft and come back.
            </Note>
          )}
        </div>
      )}

      {step === 2 && typed && (
        <div className="qi-card pt-rise pt-rise-3 flex flex-col gap-6 p-8">
          <div role="radiogroup" aria-label="What is on the label" className="flex gap-7">
            {(["lot", "serial"] as const).map((k) => (
              <label key={k} className="flex min-h-11 cursor-pointer items-center gap-3 type-body text-fg-primary">
                <input type="radio" name={`${id}-kind`} checked={unitKind === k} onChange={() => set("unitKind")(k)} className="size-5 accent-accent-bg" />
                {k === "lot" ? "Lot numbers" : "Serial numbers"}
              </label>
            ))}
          </div>
          {unitKind === "lot" ? (
            <LotRows rows={lots} onChange={set("lots")} />
          ) : (
            <label className={`flex flex-col gap-2 ${label}`}>
              One per line
              <textarea value={form.serialText} rows={9} autoFocus onChange={(e) => set("serialText")(e.target.value)} className={`${areaCls} font-mono type-body-sm`} />
            </label>
          )}
        </div>
      )}

      {step === 2 && !typed && (
        <div className="flex flex-col gap-6">
          {unknown.length > 0 && (
            <Note
              tone="danger"
              title={`${num(current?.found.length ?? 0)} of ${num(serials.length)} found. ${unknown.length === 1 ? "This one isn't" : "These aren't"} in the plant data`}
              action={
                plant?.canImport && (
                  <button
                    type="button"
                    className={btn.ghostSm}
                    onClick={() => {
                      setImportOpen(true);
                      go(1);
                    }}
                  >
                    Add an export
                  </button>
                )
              }
            >
              <span className="font-mono">{unknown.join(", ")}</span>. Fix a typo, or add a newer export if{" "}
              {unknown.length === 1 ? "it was" : "they were"} made after {plantHealth?.last_at ? day(plantHealth.last_at, tz) : "the last export"}.
            </Note>
          )}
          <Cols
            side={
              offer && defectLabel ? (
                <RejectsOffer
                tz={tz}
                  offer={offer}
                  defect={defect?.name ? defect.name.toLowerCase() : defectLabel}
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
              ) : (
                <Card title="Where to find them">
                  <p className="type-body-sm text-fg-secondary">The customer&apos;s complaint usually lists them. You can paste them with commas, spaces or line breaks.</p>
                  {wantRejects && rejects.key !== rejectsKey && (
                    <p className="flex items-center gap-2 type-body-sm text-fg-muted">
                      <Spin /> Looking for {defect?.name?.toLowerCase() ?? "matching"} rejects in the plant data…
                    </p>
                  )}
                </Card>
              )
            }
          >
            <div className="qi-card flex flex-col gap-3 p-8">
              <label htmlFor={`${id}-s`} className={label}>
                Affected serials or lots, one per line
              </label>
              <textarea
                id={`${id}-s`}
                value={form.serialText}
                rows={9}
                autoFocus
                placeholder="One per line, or separated by commas"
                aria-invalid={unknown.length ? true : undefined}
                aria-describedby={`${id}-s-status`}
                onChange={(e) => set("serialText")(e.target.value)}
                className={`${areaCls} font-mono type-body-sm`}
              />
              <div id={`${id}-s-status`} aria-live="polite" className="min-h-6 type-body-sm">
                {serials.length === 0 ? (
                  <span className="text-fg-muted">Needed to investigate. You can save a draft without them.</span>
                ) : check.state === "checking" || (check.state === "done" && !current) ? (
                  <span className="flex items-center gap-2 text-fg-muted">
                    <Spin /> Looking up {num(serials.length)} numbers…
                  </span>
                ) : check.state === "failed" ? (
                  <span className="text-danger-fg">Couldn&apos;t look them up. Try again.</span>
                ) : current && unknown.length > 0 ? (
                  <span className="text-danger-fg">
                    {num(unknown.length)} of {num(serials.length)} not found.
                  </span>
                ) : current && current.lines.length > 1 ? (
                  <span className="text-danger-fg">These {word}s come from lines {current.lines.join(", ")}. Raise one NCR per line.</span>
                ) : current ? (
                  <span className="flex items-center gap-2 text-success-fg">
                    <CircleCheck aria-hidden size={15} className="shrink-0" />
                    {num(current.found.length)} {word}{current.found.length === 1 ? "" : "s"} found{lineNote(current)}
                    {suggestedPart ? ` · ${suggestedPart}` : ""}
                    {current.first_at && current.last_at ? ` · made ${dayRange(current.first_at, current.last_at, tz)}` : ""}
                  </span>
                ) : null}
              </div>
              {current && word === "lot" && current.found.length > 0 && current.found.length <= 20 && (
                <fieldset className="flex flex-col gap-2.5 border-t border-subtle pt-5">
                  <legend className="sr-only">Pieces that came back</legend>
                  <span aria-hidden className={label}>
                    Pieces that came back, if you know
                  </span>
                  {current.found.map((lot) => (
                    <label key={lot} className="flex items-center justify-between gap-5">
                      <span className="truncate font-mono type-body-sm text-fg-primary">{lot}</span>
                      <input
                        inputMode="numeric"
                        aria-label={`Pieces that came back from ${lot}`}
                        value={form.back?.[lot] ?? ""}
                        onChange={(e) => set("back")({ ...form.back, [lot]: e.target.value.replace(/\D/g, "").slice(0, 9) })}
                        className="pt-field w-32! text-right type-body-sm tnum"
                      />
                    </label>
                  ))}
                </fieldset>
              )}
            </div>
          </Cols>
        </div>
      )}

      {step === 3 && (
        <dl className="qi-card fl-list pt-rise pt-rise-3">
          <Row k="NCR" v={titleFor(form.part.trim() || suggestedPart || "")} />
          <Row k="Plant" v={plant ? `${plant.name} (${plant.code})` : "—"} />
          <Row k="Customer" v={form.customer.trim() || "—"} />
          <Row k="Complaint" v={form.complaint.trim() || "—"} mono />
          {form.due && <Row k="8D due" v={dueDay(form.due)} />}
          <Row k="Defect" v={defect?.name ? `${defect.name} (${defect.code})` : form.defect || "Not chosen"} />
          <Row k="Affected parts" v={typed ? typedNote : current ? `${num(current.found.length)} ${word}${current.found.length === 1 ? "" : "s"}${lineNote(current)}` : `${num(serials.length)} numbers`} />
          {form.description.trim() && <Row k="What the customer saw" v={form.description.trim()} />}
        </dl>
      )}

      <div>
        {step > 0 ? (
          <button type="button" className={btn.ghostSm} onClick={() => go((step - 1) as StepIndex)} disabled={Boolean(sending)}>
            Back
          </button>
        ) : (
          <Link href={back} transitionTypes={["nav-back"]} className={btn.ghostSm}>
            Cancel
          </Link>
        )}
      </div>
    </div>
  );
}

/** The step's headline: what the person has to do, or what was just found. */
function headlineFor(step: StepIndex, fresh: "missing" | "stale" | "fresh", typed: number, check: SerialCheck | null): [string, string] {
  if (step === 0) return ["What did the customer report?", "You can change it later."];
  if (step === 3) return ["Ready to create.", "Check it once more."];
  if (step === 1) {
    if (fresh === "fresh") return ["Your plant data is up to date.", "Nothing to add."];
    if (fresh === "missing") return ["No plant data yet.", "Choose how to go on."];
    return ["Plant data is out of date.", "Add the latest export."];
  }
  if (!typed || !check) return ["Which parts are affected?", "Paste their serials or lots."];
  const n = check.unknown.length;
  const word = check.unit_kind === "lot" ? "lot" : "serial";
  if (n) return [n === 1 ? "1 number wasn't found." : `${num(n)} numbers weren't found.`, n === 1 ? "Check it once." : "Check them once."];
  if (check.lines.length > 1) return [`These come from ${check.lines.length} lines.`, "Raise one NCR per line."];
  return [typed === 1 ? `The ${word} was found.` : `All ${num(typed)} ${word}s were found.`, typed === 1 ? "" : "They come from one line."];
}

/** The plant's own rejects for the defect, ticked: confirm them as the affected parts, untick
 *  any that don't belong, or skip and type the complaint's serials. */
function RejectsOffer({
  tz,
  offer,
  defect,
  file,
  picked,
  onToggle,
  onUse,
  onSkip,
}: {
  tz: string;
  offer: DefectRejects;
  defect: string;
  file?: string;
  picked: Set<string>;
  onToggle: (serial: string) => void;
  onUse: () => void;
  onSkip: () => void;
}) {
  const [open, setOpen] = useState(false);
  const n = offer.rejects.filter((r) => picked.has(r.serial_no)).length;
  return (
    <Card title={`${num(offer.total)} ${offer.total === 1 ? "part was" : "parts were"} rejected in-house`}>
      <p className="type-body-sm text-fg-secondary">
        The plant&apos;s own inspection rejected {offer.total === 1 ? "it" : "them"} for {defect}. Add {offer.total === 1 ? "it" : "them"} if {offer.total === 1 ? "it belongs" : "they belong"}.
        {offer.total > offer.rejects.length ? ` The first ${num(offer.rejects.length)} are shown.` : ""}
      </p>
      <div className="flex flex-wrap gap-2">
        <Source>{file ?? "latest MES data"} · inspections</Source>
      </div>
      {open ? (
        <>
          <ul className="-mx-7 max-h-72 overflow-y-auto border-y border-subtle">
            {offer.rejects.map((r) => (
              <li key={r.serial_no} className="border-b border-subtle last:border-b-0">
                <label className="flex min-h-14 cursor-pointer items-center gap-3 px-7 py-2 hover:bg-sunken">
                  <input type="checkbox" checked={picked.has(r.serial_no)} onChange={() => onToggle(r.serial_no)} className="size-5 accent-accent-bg" />
                  <span className="flex min-w-0 flex-col">
                    <span className="truncate font-mono type-body-sm text-fg-primary">{r.serial_no}</span>
                    <span className="truncate type-caption text-fg-muted tnum">
                      {r.station} · {dayTime(r.at, tz)}
                    </span>
                  </span>
                </label>
              </li>
            ))}
          </ul>
          <div className="flex flex-wrap gap-2">
            <button type="button" className={btn.primarySm} disabled={n === 0} onClick={onUse}>
              Add {n === 1 ? "1 part" : `${num(n)} parts`}
            </button>
            <button type="button" className={btn.ghostSm} onClick={onSkip}>
              Not these
            </button>
          </div>
        </>
      ) : (
        <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setOpen(true)}>
          Review {offer.total === 1 ? "the part" : `the ${num(offer.total)} parts`}
        </button>
      )}
    </Card>
  );
}

function Text({ id, label, value, onChange, placeholder, mono, autoFocus }: { id: string; label: string; value: string; onChange: (v: string) => void; placeholder?: string; mono?: boolean; autoFocus?: boolean }) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="type-caption text-fg-secondary">
        {label}
      </label>
      <input id={id} value={value} maxLength={120} placeholder={placeholder} autoFocus={autoFocus} onChange={(e) => onChange(e.target.value)} className={`pt-field ${mono ? "font-mono" : ""}`} />
    </div>
  );
}

function Row({ k, v, mono }: { k: string; v: string; mono?: boolean }) {
  return (
    <div className="flex items-baseline justify-between gap-10 px-7 py-4">
      <dt className="shrink-0 type-body text-fg-muted">{k}</dt>
      <dd className={`text-right type-body font-medium text-fg-primary ${mono ? "font-mono" : ""}`}>{v}</dd>
    </div>
  );
}
