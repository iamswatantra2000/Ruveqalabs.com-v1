"use client";

import { Check, CircleAlert, CircleCheck, Download, FileText, Trash2, LoaderCircle, Pencil, Printer, RotateCcw, X } from "lucide-react";
import { usePathname, useRouter } from "next/navigation";
import { useState, type ReactNode } from "react";

import { Cite } from "./preview-parts";
import { AiSparkle, Button, ButtonLink, buttonClass } from "@/components/ui/button";
import { dayTime, field, num } from "@/features/ncr/ui";
import { apiDelete, apiPost, apiPut } from "@/lib/api/client";
import { ApiError, type CapaAction, type Factor, type NcrDetail, type Section } from "@/lib/api/types";

/** Steps 2–5 of the NCR workspace (Figma 25:1637 Find cause, 26:1741 Write 8D; Approve and Act
 *  and close follow the same card + sticky action bar pattern). Numbers come from code; AI text
 *  carries citation chips and needs a person's Accept. */

export const SECTION_TITLES: Record<string, string> = {
  D1: "Team",
  D2: "Problem description",
  D3: "Containment",
  D4: "Root cause",
  D5: "Corrective actions",
  D6: "Implement and verify",
  D7: "Prevent recurrence",
  D8: "Close and recognise",
};
const SECTION_HINT: Record<string, string> = {
  D1: "Who worked on this 8D: names, roles, the champion.",
  D2: "What, where, when, how many, how it was found.",
  D5: "The permanent fix for each confirmed cause, and the check that proves it works.",
  D6: "What was done, when, and the result of the check (for example the first parts after the fix).",
  D7: "PFMEA, control plan, work instruction and other lines or parts with the same risk.",
  D8: "Who closed it, what was learned, who to thank.",
};
const AI_SECTIONS = ["D2", "D4"];
const FROM_ACTIONS = ["D5", "D6"];

/** POST/PUT helper: busy flag, error text, refresh on success. */
function useAct() {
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
      if (advance) router.replace(pathname, { scroll: false });
      router.refresh();
      return true;
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
      return false;
    } finally {
      setBusy(null);
    }
  }
  return { busy, problem, run, setProblem };
}

function Problem({ text }: { text: string | null }) {
  if (!text) return null;
  return (
    <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
      <CircleAlert aria-hidden size={16} className="mt-0.5 shrink-0" />
      {text}
    </p>
  );
}

function Bar({ children }: { children: ReactNode }) {
  return (
    <div className="sticky bottom-4 z-[5] flex flex-wrap items-center gap-3 rounded-[12px] border border-default bg-surface px-5 py-3 shadow-overlay">{children}</div>
  );
}

function Spin({ on }: { on: boolean }) {
  return on ? <LoaderCircle aria-hidden size={16} className="animate-spin" /> : null;
}

/* ---- Step 2 · Find cause ------------------------------------------------------------------- */

export function FindCause({ ncr, canAct }: { ncr: NcrDetail; canAct: boolean }) {
  const { busy, problem, run } = useAct();
  const f = ncr.findings;
  const live = ncr.status === "contained" && canAct;
  if (!f) {
    return (
      <section className="flex flex-col items-start gap-3 app-card p-6">
        <p className="type-label text-fg-muted">Step 2 · Find cause</p>
        <h2 className="type-title-2 text-fg-primary">Rank what separates the bad parts from the good ones</h2>
        <p className="max-w-2xl type-body text-fg-secondary">
          Ruveqalabs compares the {num(ncr.containment?.parts ?? 0)} suspect parts with the same length of production before
          them: process parameters, tools, material lots, operators and inspections. Every number comes from your plant data, and
          every factor links to the rows it came from.
        </p>
        <Problem text={problem} />
        {live ? (
          <Button onClick={() => run("rank", () => apiPost(`/ncrs/${ncr.id}/findings`))} disabled={!!busy} icon={<Spin on={busy === "rank"} />}>
            {busy === "rank" ? "Ranking…" : "Rank the causes"}
          </Button>
        ) : (
          <p className="type-body-sm text-fg-muted">A quality engineer runs this step.</p>
        )}
      </section>
    );
  }
  const occurrence = f.factors.filter((x) => x.group === "occurrence");
  const escape = f.factors.filter((x) => x.group === "escape");
  const confirmed = f.factors.filter((x) => x.decision === "confirmed").length;
  const undecided = f.factors.filter((x) => !x.decision).length;
  const decide = (x: Factor, decision: string) =>
    run(`${x.id}-${decision}`, () => apiPost(`/ncrs/${ncr.id}/findings/${x.id}/decision`, { decision }));
  return (
    <div className="flex flex-col gap-5">
      <section className="flex flex-col gap-1">
        <p className="type-label text-fg-muted">Step 2 · Find cause</p>
        <h2 className="type-title-2 text-fg-primary">
          {f.factors.length} factor{f.factors.length === 1 ? "" : "s"} set the bad parts apart
        </h2>
        <p className="type-body-sm text-fg-secondary">
          {num(f.counts.returned)} affected and {num(f.counts.bad - f.counts.returned)} in-house rejects compared with{" "}
          {num(f.counts.good)} good parts made {dayTime(f.window.from_ts)} – {dayTime(f.window.to_ts)}. Ranked{" "}
          {dayTime(f.computed_at)}.
        </p>
      </section>
      <div className="grid gap-5 xl:grid-cols-[1fr_340px]">
        <div className="flex flex-col gap-4">
          <FactorGroup title="Why it happened" factors={occurrence} live={live} busy={busy} decide={decide} />
          <FactorGroup title="Why it wasn't caught" factors={escape} live={live} busy={busy} decide={decide} />
          {f.factors.length === 0 && (
            <p className="app-card p-5 type-body text-fg-secondary">
              No factor separates the bad parts from the good ones in this window. Check the plant data covers the range, or
              write the root cause from your own investigation.
            </p>
          )}
        </div>
        <div className="flex flex-col gap-4">
          {f.ruled_out.length > 0 && (
            <section className="flex flex-col gap-3 app-card p-4">
              <h3 className="type-label text-fg-muted">Ruled out</h3>
              <ul className="flex flex-col gap-3">
                {f.ruled_out.map((r) => (
                  <li key={r.key} className="flex flex-col gap-0.5">
                    <span className="flex items-center gap-1.5 type-body-sm font-medium text-fg-primary">
                      <X aria-hidden size={14} className="text-fg-muted" />
                      {r.label}
                    </span>
                    <span className="type-caption text-fg-secondary">{r.why}</span>
                  </li>
                ))}
              </ul>
            </section>
          )}
          {f.timeline.length > 0 && (
            <section className="flex flex-col gap-3 app-card p-4">
              <h3 className="type-label text-fg-muted">What changed on the line</h3>
              <ol className="flex flex-col gap-2 border-l border-default pl-3">
                {f.timeline.map((t) => (
                  <li key={`${t.at}-${t.label}`} className="flex flex-col">
                    <span className="type-caption text-fg-muted tnum">{dayTime(t.at)}</span>
                    <span className="type-body-sm text-fg-primary">{t.label}</span>
                  </li>
                ))}
              </ol>
            </section>
          )}
        </div>
      </div>
      {live && (
        <Bar>
          <Problem text={problem} />
          <span className="type-body-sm text-fg-secondary">
            {undecided ? `${undecided} factor${undecided === 1 ? "" : "s"} to confirm or dismiss` : `${confirmed} confirmed`}
          </span>
          <span className="flex-1" />
          <Button variant="ghost" onClick={() => run("rank", () => apiPost(`/ncrs/${ncr.id}/findings`))} disabled={!!busy} icon={<RotateCcw aria-hidden size={16} />}>
            Rank again
          </Button>
          <Button
            onClick={() => run("confirm", () => apiPost(`/ncrs/${ncr.id}/causes/confirm`), true)}
            disabled={!!busy || undecided > 0 || confirmed === 0}
            icon={<Spin on={busy === "confirm"} />}
          >
            Confirm causes and write the 8D
          </Button>
        </Bar>
      )}
    </div>
  );
}

function FactorGroup({
  title,
  factors,
  live,
  busy,
  decide,
}: {
  title: string;
  factors: Factor[];
  live: boolean;
  busy: string | null;
  decide: (x: Factor, d: string) => void;
}) {
  if (!factors.length) return null;
  return (
    <section className="flex flex-col gap-3">
      <h3 className="type-label text-fg-muted">{title}</h3>
      {factors.map((x) => (
        <article
          key={x.id}
          className={`flex flex-col gap-3 app-card p-5 ${x.decision === "dismissed" ? "opacity-60" : ""} ${x.decision === "confirmed" ? "border-success-border" : ""}`}
        >
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="flex min-w-0 flex-col gap-1">
              <span className="font-mono type-caption text-fg-muted">{x.id}</span>
              <h4 className="type-title-3 text-fg-primary">{x.label}</h4>
            </div>
            <Score value={x.score} />
          </div>
          <p className="type-body text-fg-secondary">{x.why}</p>
          {x.evidence.length > 0 && (
            <ul className="flex flex-col gap-1.5 rounded-input border border-subtle bg-sunken p-3">
              {x.evidence.map((e) => (
                <li key={e.id} className="flex flex-wrap items-baseline gap-2 type-body-sm text-fg-primary">
                  <Cite>
                    {e.table} · row {num(e.source_row)}
                  </Cite>
                  <span className="min-w-0">{e.summary}</span>
                </li>
              ))}
            </ul>
          )}
          <div className="flex flex-wrap items-center gap-2">
            {x.decision === "confirmed" && (
              <span className="inline-flex items-center gap-1 type-body-sm font-medium text-success-fg">
                <CircleCheck aria-hidden size={16} /> Confirmed as a cause
              </span>
            )}
            {x.decision === "dismissed" && <span className="type-body-sm text-fg-muted">Dismissed</span>}
            {live && (
              <>
                <span className="flex-1" />
                {x.decision !== "confirmed" && (
                  <Button size="sm" variant="secondary" disabled={!!busy} onClick={() => decide(x, "confirmed")} icon={<Check aria-hidden size={14} />}>
                    Confirm
                  </Button>
                )}
                {x.decision !== "dismissed" && (
                  <Button size="sm" variant="ghost" disabled={!!busy} onClick={() => decide(x, "dismissed")}>
                    Dismiss
                  </Button>
                )}
                {x.decision && (
                  <Button size="sm" variant="ghost" disabled={!!busy} onClick={() => decide(x, "")}>
                    Undo
                  </Button>
                )}
              </>
            )}
          </div>
        </article>
      ))}
    </section>
  );
}

/** How strongly a factor separates bad from good: share of affected parts minus share of good. */
function Score({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  const word = value >= 0.6 ? "Strong" : value >= 0.4 ? "Clear" : "Weak";
  return (
    <span className="flex shrink-0 flex-col items-end gap-1" title="Share of affected parts with it, minus share of good parts with it">
      <span className="type-caption text-fg-secondary">
        {word} · {pct} pts
      </span>
      <span aria-hidden className="h-1.5 w-24 overflow-hidden rounded-full bg-sunken">
        <span className="block h-full rounded-full bg-accent-bg" style={{ width: `${Math.max(4, pct)}%` }} />
      </span>
    </span>
  );
}

/* ---- Step 3 · Write 8D ---------------------------------------------------------------------- */

/** D5 + D6 as one list: each action with its owner, due date and how we'll know it worked.
 *  The D5 and D6 text in the report is built from this list, so nothing is typed twice. */
function ActionsCard({ ncr, live }: { ncr: NcrDetail; live: boolean }) {
  const { busy, problem, run } = useAct();
  return (
    <section aria-labelledby="d5-h" className="app-card flex flex-col gap-3 p-5">
      <header className="flex flex-wrap items-center gap-2">
        <span className="font-mono type-caption text-fg-muted">D5 · D6</span>
        <h3 id="d5-h" className="type-title-3 text-fg-primary">
          Actions and how you&apos;ll check them
        </h3>
      </header>
      <p className="type-body-sm text-fg-secondary">
        One fix for each confirmed cause (why it happened and why it wasn&apos;t caught), who owns it, by when, and the check that
        will prove it worked. D5 and D6 in the report are written from this list.
      </p>
      {ncr.actions.length > 0 ? (
        <ul className="flex flex-col divide-y divide-subtle">
          {ncr.actions.map((a) => (
            <li key={a.id} className="flex flex-col gap-1 py-2.5">
              <div className="flex flex-wrap items-center gap-3">
                <KindChip kind={a.kind} />
                <span className="min-w-0 flex-1 type-body text-fg-primary">{a.title}</span>
                <span className="type-body-sm text-fg-secondary">{a.owner}</span>
                <span className="type-body-sm tnum text-fg-secondary">due {a.due_on}</span>
                {live && (
                  <Button
                    size="sm"
                    variant="ghost"
                    aria-label={`Remove ${a.title}`}
                    disabled={!!busy}
                    icon={<Trash2 aria-hidden size={14} />}
                    onClick={() => run(`rm-${a.id}`, () => apiDelete(`/ncrs/${ncr.id}/actions/${a.id}`))}
                  >
                    Remove
                  </Button>
                )}
              </div>
              <p className={`pl-1 type-caption ${a.check ? "text-fg-muted" : "text-warning-fg"}`}>
                Check: {a.check ?? "not set yet"}
              </p>
            </li>
          ))}
        </ul>
      ) : (
        <p className="type-body-sm text-fg-muted">No actions yet. Start with the fix for the main cause.</p>
      )}
      <Problem text={problem} />
      {live && <NewAction ncrId={ncr.id} needCheck />}
    </section>
  );
}

function KindChip({ kind }: { kind: CapaAction["kind"] }) {
  return (
    <span className={`rounded-full border px-2 py-0.5 type-caption ${kind === "corrective" ? "border-accent-border bg-accent-subtle text-accent-fg" : "border-default bg-sunken text-fg-secondary"}`}>
      {kind === "corrective" ? "Corrective" : "Preventive"}
    </span>
  );
}

export function Write8D({ ncr, canAct }: { ncr: NcrDetail; canAct: boolean }) {
  const { busy, problem, run } = useAct();
  const live = ncr.status === "drafting" && canAct;
  const report = ncr.report ?? {};
  const keys = Object.keys(SECTION_TITLES) as (keyof typeof SECTION_TITLES)[];
  const missing = keys.filter((k) => !report[k as keyof typeof report]?.text);
  const pending = keys.filter((k) => {
    const s = report[k as keyof typeof report];
    return s && !s.accepted && !FROM_ACTIONS.includes(k);
  });
  const noCorrective = !ncr.actions.some((a) => a.kind === "corrective");
  const noCheck = ncr.actions.some((a) => !a.check);
  const todo = missing.filter((k) => !FROM_ACTIONS.includes(k));
  return (
    <div className="flex flex-col gap-5">
      <section className="flex flex-col gap-1">
        <p className="type-label text-fg-muted">Step 3 · Write 8D</p>
        <h2 className="type-title-2 text-fg-primary">
          {keys.length - missing.length} of {keys.length} sections written
        </h2>
        <p className="type-body-sm text-fg-secondary">
          The AI drafts D2 and D4 from your confirmed causes; every sentence points at the plant rows behind it. You write the
          rest. Nothing goes to the customer until a quality head approves.
        </p>
      </section>
      {ncr.review_note && ncr.status === "drafting" && (
        <p className="flex items-start gap-2 rounded-input border border-warning-border bg-warning-bg px-4 py-3 type-body text-warning-fg">
          <CircleAlert aria-hidden size={18} className="mt-0.5 shrink-0" />
          <span>
            <strong>Returned by the approver:</strong> {ncr.review_note}
          </span>
        </p>
      )}
      {!ncr.ai_available && live && (
        <p className="rounded-input border border-ai-border bg-ai-bg px-4 py-3 type-body-sm text-ai-fg">
          AI drafting isn&apos;t switched on in this workspace, so write D2 and D4 yourself. The findings from Find cause are
          shown next to them.
        </p>
      )}
      {keys.map((k) =>
        k === "D5" ? (
          <ActionsCard key={k} ncr={ncr} live={live} />
        ) : k === "D6" ? null : (
          <SectionCard key={k} id={k} ncr={ncr} section={report[k as keyof typeof report]} live={live} />
        ),
      )}
      {live && (
        <Bar>
          <Problem text={problem} />
          <span className="type-body-sm text-fg-secondary">
            {todo.length
              ? `To write: ${todo.join(", ")}`
              : noCorrective
                ? "Add at least one corrective action (D5)"
                : noCheck
                  ? "Say how each action will be checked (D6)"
                  : pending.length
                    ? `Accept or edit the AI draft in ${pending.join(", ")}`
                    : "Ready for approval"}
          </span>
          <span className="flex-1" />
          {ncr.approvers.length ? (
            <span className="type-caption text-fg-muted">Goes to {ncr.approvers.join(" or ")}</span>
          ) : (
            <span className="type-caption text-warning-fg">No one else in this plant can approve 8Ds yet. Ask your plant admin.</span>
          )}
          <Button
            onClick={() => run("submit", () => apiPost(`/ncrs/${ncr.id}/submit`), true)}
            disabled={!!busy || todo.length > 0 || noCorrective || noCheck || pending.length > 0 || ncr.approvers.length === 0}
            icon={<Spin on={busy === "submit"} />}
          >
            Send for approval
          </Button>
        </Bar>
      )}
    </div>
  );
}

const SOURCE: Record<string, { label: string; tone: string }> = {
  ai: { label: "AI draft", tone: "border-ai-border bg-ai-bg text-ai-fg" },
  ai_edited: { label: "AI draft, edited", tone: "border-ai-border bg-ai-bg text-ai-fg" },
  person: { label: "Written by a person", tone: "border-default bg-sunken text-fg-secondary" },
  code: { label: "From containment", tone: "border-info-border bg-info-bg text-info-fg" },
  actions: { label: "From the actions list", tone: "border-info-border bg-info-bg text-info-fg" },
};

function SectionCard({ id, ncr, section, live }: { id: string; ncr: NcrDetail; section?: Section; live: boolean }) {
  const { busy, problem, run } = useAct();
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState(section?.text ?? "");
  const isAi = AI_SECTIONS.includes(id);
  const aiDraft = section && (section.source === "ai" || section.source === "ai_edited") && section.sentences;
  const save = (accept: boolean, body?: string) =>
    run(accept ? "accept" : "save", () => apiPut(`/ncrs/${ncr.id}/report/${id}`, { text: body ?? null, accept })).then((ok) => ok && setEditing(false));
  const draft = () => run("draft", () => apiPost(`/ncrs/${ncr.id}/report/${id}/draft`));
  const showEditor = live && (editing || (!section?.text && !(isAi && ncr.ai_available)));
  const src = section ? SOURCE[section.source] : null;
  return (
    <section aria-labelledby={`sec-${id}`} className={`flex flex-col gap-3 app-card p-5 ${aiDraft && !section?.accepted ? "border-ai-border" : ""}`}>
      <header className="flex flex-wrap items-center gap-2">
        <span className="font-mono type-caption text-fg-muted">{id}</span>
        <h3 id={`sec-${id}`} className="type-title-3 text-fg-primary">
          {SECTION_TITLES[id]}
        </h3>
        {src && <span className={`rounded-full border px-2 py-0.5 type-caption ${src.tone}`}>{src.label}</span>}
        {section?.accepted && section.source !== "code" && (
          <span className="inline-flex items-center gap-1 type-caption text-success-fg">
            <Check aria-hidden size={12} /> Accepted
          </span>
        )}
        <span className="flex-1" />
        {live && section?.text && !editing && (
          <Button
            size="sm"
            variant="ghost"
            onClick={() => {
              setText(section.text);
              setEditing(true);
            }}
            icon={<Pencil aria-hidden size={14} />}
          >
            Edit
          </Button>
        )}
      </header>

      {!section?.text && !showEditor && (
        <div className="flex flex-col items-start gap-2 rounded-input border border-dashed border-ai-border bg-ai-bg p-4">
          <p className="type-body-sm text-ai-fg">
            {id === "D4"
              ? "Draft the root cause from the confirmed causes: why it happened, why it wasn't caught, and what was ruled out."
              : "Draft the problem statement from the complaint, the suspect range and the containment."}
          </p>
          {live && (
            <div className="flex gap-2">
              <Button variant="ai" size="sm" onClick={draft} disabled={!!busy}>
                {busy === "draft" ? "Drafting… this can take a minute" : "Draft with AI"}
              </Button>
              <Button size="sm" variant="ghost" onClick={() => setEditing(true)}>
                Write it myself
              </Button>
            </div>
          )}
        </div>
      )}

      {section?.text && !editing && (aiDraft && section.source === "ai" ? <AiBody section={section} /> : <p className="whitespace-pre-line type-body text-fg-primary">{section.text}</p>)}

      {section?.gaps && section.gaps.length > 0 && !editing && (
        <div className="flex flex-col gap-1 rounded-input border border-warning-border bg-warning-bg p-3">
          <p className="type-label text-warning-fg">Still to check</p>
          <ul className="list-disc pl-5 type-body-sm text-warning-fg">
            {section.gaps.map((g) => (
              <li key={g}>{g}</li>
            ))}
          </ul>
        </div>
      )}
      {section?.removed && section.removed.length > 0 && !editing && (
        <details className="type-caption text-fg-muted">
          <summary className="cursor-pointer">
            {section.removed.length} sentence{section.removed.length === 1 ? "" : "s"} removed by the citation check
          </summary>
          <ul className="mt-2 flex flex-col gap-1">
            {section.removed.map((r) => (
              <li key={r.text}>
                <span className="line-through">{r.text}</span> <span>({r.reason})</span>
              </li>
            ))}
          </ul>
        </details>
      )}

      {showEditor && (
        <div className="flex flex-col gap-2">
          <label htmlFor={`txt-${id}`} className="type-body-sm text-fg-secondary">
            {SECTION_HINT[id] ?? "Write this section."}
          </label>
          <textarea id={`txt-${id}`} rows={id === "D4" ? 12 : 5} value={text} onChange={(e) => setText(e.target.value)} className={`py-3 ${field}`} maxLength={12000} />
          <div className="flex flex-wrap gap-2">
            <Button size="sm" onClick={() => save(true, text)} disabled={!!busy || !text.trim()} icon={<Spin on={busy === "save" || busy === "accept"} />}>
              Save
            </Button>
            {(editing || section?.text) && (
              <Button size="sm" variant="ghost" onClick={() => setEditing(false)}>
                Cancel
              </Button>
            )}
          </div>
        </div>
      )}

      {live && aiDraft && !editing && (
        <div className="flex flex-wrap items-center gap-2">
          {!section?.accepted && (
            <Button size="sm" onClick={() => save(true)} disabled={!!busy} icon={<Check aria-hidden size={14} />}>
              Accept
            </Button>
          )}
          <Button size="sm" variant="ghost" onClick={draft} disabled={!!busy} icon={busy === "draft" ? <Spin on /> : <AiSparkle size={14} />}>
            {busy === "draft" ? "Drafting…" : "Draft again"}
          </Button>
          <span className="type-caption text-fg-muted">
            {section?.model} · {section?.drafted_at ? dayTime(section.drafted_at) : ""}
          </span>
        </div>
      )}
      <Problem text={problem} />
    </section>
  );
}

function AiBody({ section }: { section: Section }) {
  const sources = section.sources ?? {};
  const chip = (c: string) => (
    <span key={c} title={sources[c]}>
      <Cite>{c}</Cite>
    </span>
  );
  const parts: [string, string][] = [
    ["occurrence", "Why it happened"],
    ["escape", "Why it wasn't caught"],
    ["ruled_out", "Ruled out"],
  ];
  const sentences = section.sentences ?? [];
  const grouped = sentences.some((s) => s.part);
  return (
    <div className="flex flex-col gap-4">
      {(grouped ? parts : [["", ""]]).map(([key, head]) => {
        const ss = grouped ? sentences.filter((s) => s.part === key) : sentences;
        const ws = (section.whys ?? []).filter((w) => w.part === key);
        if (!ss.length && !ws.length) return null;
        return (
          <div key={key || "all"} className="flex flex-col gap-2">
            {head && <h4 className="type-label text-fg-muted">{head}</h4>}
            <p className="type-body text-fg-primary">
              {ss.map((s, i) => (
                <span key={i}>
                  {s.text} {s.cites.map(chip)}{" "}
                </span>
              ))}
            </p>
            {ws.length > 0 && (
              <ol className="flex flex-col gap-1 border-l-2 border-ai-border pl-3">
                {ws.map((w, i) => (
                  <li key={i} className="type-body-sm text-fg-secondary">
                    <span className="font-medium text-fg-primary">Why {i + 1}:</span> {w.why} → {w.because} {w.cites.map(chip)}
                  </li>
                ))}
              </ol>
            )}
          </div>
        );
      })}
    </div>
  );
}

/* ---- Step 4 · Approve ----------------------------------------------------------------------- */

/** "8D at a glance": what a reader needs if they read nothing else (same box as the PDF). */
function Glance({ ncr }: { ncr: NcrDetail }) {
  const report = ncr.report ?? {};
  const confirmed = (ncr.findings?.factors ?? []).filter((f) => f.decision === "confirmed");
  const occurrence = confirmed.filter((f) => f.group === "occurrence").map((f) => f.label);
  const escape = confirmed.filter((f) => f.group === "escape").map((f) => f.label);
  const done = ncr.actions.filter((a) => a.status === "done").length;
  const problem = report.D2?.text?.split(". ").slice(0, 2).join(". ");
  const rows: [string, string | undefined][] = [
    ["Problem", problem ? (problem.endsWith(".") ? problem : `${problem}.`) : undefined],
    ["Contained", report.D3?.text],
    ["Why it happened", occurrence.join("; ") || undefined],
    ["Why it wasn't caught", escape.join("; ") || undefined],
    ["Actions", ncr.actions.length ? `${done} of ${ncr.actions.length} done` : undefined],
  ];
  return (
    <section aria-label="8D at a glance" className="flex flex-col gap-2 rounded-lg border border-default bg-sunken p-4">
      <h3 className="type-label text-fg-muted">8D at a glance</h3>
      <dl className="grid grid-cols-[10rem_1fr] gap-x-4 gap-y-2">
        {rows.map(([k, v]) => (
          <div key={k} className="contents">
            <dt className="type-body-sm font-medium text-fg-secondary">{k}</dt>
            <dd className={`type-body-sm ${v ? "text-fg-primary" : "text-fg-muted"}`}>{v ?? "Not yet"}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

export function ReportView({ ncr }: { ncr: NcrDetail }) {
  const report = ncr.report ?? {};
  return (
    <div className="flex flex-col gap-4">
      <Glance ncr={ncr} />
      {Object.entries(SECTION_TITLES).map(([k, title]) => {
        const s = report[k as keyof typeof report];
        return (
          <section key={k} className="flex flex-col gap-1.5 border-b border-subtle pb-4 last:border-0">
            <h3 className="flex items-center gap-2 type-title-3 text-fg-primary">
              <span className="font-mono type-caption text-fg-muted">{k}</span>
              {title}
              {s && SOURCE[s.source] && s.source !== "person" && <span className={`rounded-full border px-2 py-0.5 type-caption ${SOURCE[s.source]?.tone}`}>{SOURCE[s.source]?.label}</span>}
            </h3>
            {s?.text ? <p className="whitespace-pre-line type-body text-fg-primary">{s.text}</p> : <p className="type-body-sm text-fg-muted">Not written.</p>}
          </section>
        );
      })}
    </div>
  );
}

export function Approve({ ncr, canApprove, meId }: { ncr: NcrDetail; canApprove: boolean; meId: string }) {
  const { busy, problem, run } = useAct();
  const [returning, setReturning] = useState(false);
  const [note, setNote] = useState("");
  const live = ncr.status === "in_review";
  const own = ncr.people.submitted_by_id === meId;
  return (
    <div className="flex flex-col gap-5">
      <section className="flex flex-col gap-1">
        <p className="type-label text-fg-muted">Step 4 · Approve</p>
        <h2 className="type-title-2 text-fg-primary">{live ? "The 8D is waiting for a quality head" : ncr.approved_at ? "Approved" : "Not sent yet"}</h2>
        <p className="type-body-sm text-fg-secondary">
          {ncr.submitted_at && `Sent by ${ncr.people.submitted_by ?? "the author"} · ${dayTime(ncr.submitted_at)}`}
          {ncr.approved_at && ` · approved by ${ncr.people.approved_by ?? "the quality head"} · ${dayTime(ncr.approved_at)}`}
        </p>
      </section>
      <div className="app-card p-6">
        <ReportView ncr={ncr} />
      </div>
      {live && (
        <Bar>
          <Problem text={problem} />
          {!canApprove ? (
            <span className="type-body-sm text-fg-secondary">A quality head approves this 8D. You&apos;ll see it move here.</span>
          ) : own ? (
            <span className="type-body-sm text-fg-secondary">You sent this 8D, so another quality head approves it.</span>
          ) : returning ? (
            <>
              <label htmlFor="note" className="sr-only">
                What needs changing
              </label>
              <input id="note" value={note} onChange={(e) => setNote(e.target.value)} placeholder="What needs changing?" className={`h-9 min-w-72 flex-1 ${field}`} maxLength={2000} />
              <Button variant="ghost" onClick={() => setReturning(false)}>
                Cancel
              </Button>
              <Button variant="secondary" disabled={!!busy || !note.trim()} onClick={() => run("return", () => apiPost(`/ncrs/${ncr.id}/review`, { approve: false, note }), true)}>
                Return to author
              </Button>
            </>
          ) : (
            <>
              <span className="type-body-sm text-fg-secondary">Read every section, then approve or return it with a reason.</span>
              <span className="flex-1" />
              <Button variant="ghost" onClick={() => setReturning(true)}>
                Return
              </Button>
              <Button onClick={() => run("approve", () => apiPost(`/ncrs/${ncr.id}/review`, { approve: true }), true)} disabled={!!busy} icon={<Spin on={busy === "approve"} />}>
                Approve 8D
              </Button>
            </>
          )}
        </Bar>
      )}
    </div>
  );
}

/* ---- Step 5 · Act and close ----------------------------------------------------------------- */

export function ActClose({ ncr, canAct, canApprove }: { ncr: NcrDetail; canAct: boolean; canApprove: boolean }) {
  const { busy, problem, run } = useAct();
  const closed = ncr.status === "closed";
  const live = ncr.status === "approved";
  const open = ncr.actions.filter((a) => a.status !== "done").length;
  return (
    <div className="flex flex-col gap-5">
      <section className="flex flex-wrap items-end justify-between gap-3">
        <div className="flex flex-col gap-1">
          <p className="type-label text-fg-muted">Step 5 · Act and close</p>
          <h2 className="type-title-2 text-fg-primary">
            {closed ? "Closed" : ncr.actions.length ? `${ncr.actions.length - open} of ${ncr.actions.length} actions done` : "Plan the actions"}
          </h2>
          <p className="type-body-sm text-fg-secondary">
            {closed
              ? `Closed by ${ncr.people.closed_by ?? "the quality head"} · ${ncr.closed_at ? dayTime(ncr.closed_at) : ""}`
              : "Each corrective and preventive action gets an owner and a due date. The quality head closes the NCR when all are done."}
          </p>
        </div>
        <div className="flex gap-2">
          <ButtonLink href={`/ncrs/${ncr.id}/report`} variant="ghost" icon={<Printer aria-hidden size={16} />}>
            View 8D
          </ButtonLink>
          <PdfLink id={ncr.id} />
        </div>
      </section>
      <section className="flex flex-col gap-2 app-card p-5">
        {ncr.actions.length === 0 && <p className="type-body-sm text-fg-muted">No actions yet.</p>}
        <ul className="flex flex-col divide-y divide-subtle">
          {ncr.actions.map((a) => (
            <ActionRow key={a.id} a={a} ncr={ncr} live={live && canAct} />
          ))}
        </ul>
        {live && canAct && <NewAction ncrId={ncr.id} />}
      </section>
      {live && (
        <Bar>
          <Problem text={problem} />
          <span className="type-body-sm text-fg-secondary">
            {!ncr.actions.length ? "Add at least one corrective action." : open ? `${open} action${open === 1 ? "" : "s"} still open.` : "Every action is done."}
          </span>
          <span className="flex-1" />
          {canApprove ? (
            <Button onClick={() => run("close", () => apiPost(`/ncrs/${ncr.id}/close`))} disabled={!!busy || open > 0 || !ncr.actions.length} icon={<Spin on={busy === "close"} />}>
              Close NCR
            </Button>
          ) : (
            <span className="type-body-sm text-fg-muted">A quality head closes the NCR.</span>
          )}
        </Bar>
      )}
    </div>
  );
}

function ActionRow({ a, ncr, live }: { a: CapaAction; ncr: NcrDetail; live: boolean }) {
  const { busy, problem, run } = useAct();
  const [finishing, setFinishing] = useState(false);
  const [evidence, setEvidence] = useState("");
  const late = a.status !== "done" && new Date(a.due_on) < new Date(new Date().toDateString());
  return (
    <li className="flex flex-col gap-2 py-3">
      <div className="flex flex-wrap items-center gap-3">
        <KindChip kind={a.kind} />
        <span className="min-w-0 flex-1 type-body text-fg-primary">{a.title}</span>
        <span className="type-body-sm text-fg-secondary">{a.owner}</span>
        <span className={`type-body-sm tnum ${late ? "text-danger-fg" : "text-fg-secondary"}`}>due {a.due_on}</span>
        {a.status === "done" ? (
          <span className="inline-flex items-center gap-1 type-body-sm text-success-fg">
            <CircleCheck aria-hidden size={16} /> Done
          </span>
        ) : (
          live &&
          !finishing && (
            <Button size="sm" variant="secondary" onClick={() => setFinishing(true)}>
              Mark done
            </Button>
          )
        )}
      </div>
      {a.check && a.status !== "done" && <p className="pl-1 type-caption text-fg-muted">Check planned: {a.check}</p>}
      {a.status === "done" && a.evidence && (
        <p className="pl-1 type-caption text-fg-muted">
          {a.check ? `Planned: ${a.check} · ` : ""}Result: {a.evidence}
          {ncr.people[a.id] ? ` · ${ncr.people[a.id]}` : ""}
          {a.done_at ? ` · ${dayTime(a.done_at)}` : ""}
        </p>
      )}
      {finishing && (
        <div className="flex flex-wrap gap-2">
          <input aria-label="How was it checked" value={evidence} onChange={(e) => setEvidence(e.target.value)} placeholder={a.check ? `Result of: ${a.check}` : "How was it checked? e.g. first 50 parts after the fix all in limit"} className={`h-9 min-w-72 flex-1 ${field}`} />
          <Button size="sm" variant="ghost" onClick={() => setFinishing(false)}>
            Cancel
          </Button>
          <Button size="sm" disabled={!!busy || evidence.trim().length < 3} onClick={() => run("done", () => apiPost(`/ncrs/${ncr.id}/actions/${a.id}/done`, { evidence }))}>
            Done
          </Button>
        </div>
      )}
      <Problem text={problem} />
    </li>
  );
}

function NewAction({ ncrId, needCheck = false }: { ncrId: string; needCheck?: boolean }) {
  const { busy, problem, run } = useAct();
  const [kind, setKind] = useState<"corrective" | "preventive">("corrective");
  const [title, setTitle] = useState("");
  const [owner, setOwner] = useState("");
  const [due, setDue] = useState("");
  const [check, setCheck] = useState("");
  async function add() {
    const ok = await run("add", () => apiPost(`/ncrs/${ncrId}/actions`, { kind, title, owner, due_on: due, check: check.trim() || null }));
    if (ok) {
      setTitle("");
      setOwner("");
      setDue("");
      setCheck("");
    }
  }
  return (
    <div className="flex flex-col gap-2 border-t border-subtle pt-3">
      <p className="type-label text-fg-muted">Add an action</p>
      <div className="flex flex-wrap gap-2">
        <select aria-label="Kind" value={kind} onChange={(e) => setKind(e.target.value as "corrective" | "preventive")} className={`h-9 ${field}`}>
          <option value="corrective">Corrective</option>
          <option value="preventive">Preventive</option>
        </select>
        <input aria-label="Action" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Add press-force alarm at 192 kN on ST20" className={`h-9 min-w-72 flex-1 ${field}`} />
        <input aria-label="Owner" value={owner} onChange={(e) => setOwner(e.target.value)} placeholder="Owner" className={`h-9 w-40 ${field}`} />
        <input aria-label="Due date" type="date" value={due} onChange={(e) => setDue(e.target.value)} className={`h-9 ${field}`} />
      </div>
      <div className="flex flex-wrap gap-2">
        <input
          aria-label="How you'll check it worked"
          value={check}
          onChange={(e) => setCheck(e.target.value)}
          placeholder={`How you'll check it worked${needCheck ? "" : " (optional)"}, e.g. first 500 parts after the fix all 160–190 kN`}
          className={`h-9 min-w-72 flex-1 ${field}`}
          maxLength={500}
        />
        <Button size="sm" onClick={add} disabled={!!busy || title.trim().length < 3 || !owner.trim() || !due || (needCheck && check.trim().length < 3)} icon={<Spin on={busy === "add"} />}>
          Add
        </Button>
      </div>
      <Problem text={problem} />
    </div>
  );
}

/** The 8D as a PDF file, built by the API (same layout the customer gets). A plain link, so the
 *  browser downloads it with the session cookie. */
export function PdfLink({ id }: { id: string }) {
  return (
    <a href={`/api/ncrs/${id}/report.pdf`} download className={`${buttonClass("secondary", "md", "")} print:hidden`}>
      <Download aria-hidden size={16} />
      Download PDF
    </a>
  );
}

export function PrintButton() {
  return (
    <Button variant="secondary" onClick={() => window.print()} icon={<FileText aria-hidden size={16} />} className="print:hidden">
      Print or save as PDF
    </Button>
  );
}
