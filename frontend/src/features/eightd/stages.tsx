"use client";

import { Loader } from "@/features/portal/loader";
import { ArrowRight, ChevronDown, CircleCheck } from "lucide-react";
import Link from "next/link";
import { useState, type ReactNode } from "react";

import { Photos } from "./photos";
import { dueDay, FormLink, Glance, KindTag, PdfLink, ReportSection, SECTION_TITLES, sectionOf, SOURCE, Sources, WordLink } from "./report-parts";
import { useAct } from "./use-act";
import { SupplierCard } from "@/features/supplier/card";
import { emptyWhys, filledWhys, unfinished, WhyEditor, type WhyRows } from "./why-editor";
import { WhyList } from "./why-list";
import { TABLE_LABEL } from "@/features/imports/format";
import { pieceWord, unitWord } from "@/features/ncr/by-hand";
import { btn, ByHand, Calm, Card, Cols, Group, Note, Problem, Source, Spin, Tag } from "@/features/ncr/flow-ui";
import { isWritten, WRITE_ITEMS, writtenCount } from "@/features/ncr/stage-progress";
import { StepPage } from "@/features/ncr/step-page";
import { dayTime, num, today } from "@/features/ncr/ui";
import { apiDelete, apiPost, apiPut } from "@/lib/api/client";
import { type CapaAction, type Factor, type NcrDetail, type PhotoSection, type Section } from "@/lib/api/types";

/** Steps 2–5 of the NCR workspace (Figma 08–11). Numbers come from code; AI text carries its
 *  sources and needs a person's Accept. */

const SECTION_HINT: Record<string, string> = {
  D1: "Who worked on this 8D: names, roles, the champion.",
  D2: "What, where, when, how many, how it was found.",
  D4: "Why it happened, and why it wasn't caught.",
  D7: "PFMEA, control plan, work instruction, and other lines or parts with the same risk.",
  D8: "Who closed it, what was learned, who to thank.",
};
const AI_SECTIONS = ["D2", "D4"];
const PHOTO_SECTIONS = ["D2", "D3", "D4"]; // D6 gets its photos once the fix is made

/* ---- Step 2 · Find cause ------------------------------------------------------------------- */

export function FindCause({ ncr, canAct, canMarkSupplier = false }: { ncr: NcrDetail; canAct: boolean; canMarkSupplier?: boolean }) {
  const { busy, problem, run } = useAct();
  const [adding, setAdding] = useState(false);
  const f = ncr.findings;
  const live = ncr.status === "contained" && canAct;
  const rank = () => run("rank", () => apiPost(`/ncrs/${ncr.id}/findings`));

  if (!f) {
    const ranking = busy === "rank";
    return (
      <StepPage
        ncr={ncr}
        shown={1}
        lead={ranking ? "Comparing the parts." : "Why did these parts fail?"}
        rest={ranking ? "This won't take long." : "Compare them with good ones."}
        problem={problem}
        actions={
          live && (
            <button type="button" className={btn.primary} onClick={rank} disabled={!!busy}>
              <Spin on={ranking} />
              {ranking ? "Ranking…" : "Rank the causes"}
            </button>
          )
        }
      >
        <div className="pt-rise pt-rise-3 flex flex-col gap-6" aria-busy={ranking || undefined}>
          <div className="grid gap-6 sm:grid-cols-2">
            <section className="qi-card flex flex-col gap-2 p-8">
              <h2 className="type-body font-semibold text-fg-secondary">
                <span className="qi-value mr-2.5 text-fg-primary tnum">{num(ncr.containment?.parts ?? 0)}</span>suspect {pieceWord(ncr.containment?.unit_kind ?? "serial", 2)}
              </h2>
              <p className="type-body-sm text-fg-muted">The range you blocked in Contain.</p>
            </section>
            <section className="qi-card flex flex-col justify-end gap-2 p-8">
              <h2 className="type-body font-semibold text-fg-secondary">Good {unitWord(ncr.unit_kind, 2)}</h2>
              <p className="type-body-sm text-fg-muted">{ncr.unit_kind === "lot" ? "The month before them." : "The same length of production, just before them."}</p>
            </section>
          </div>
          <Card title="What gets compared">
            <p className="type-body text-fg-secondary">
              Process values, tools, material lots, operators and inspections. Every number comes from your plant data and links to the rows it came from.
            </p>
          </Card>
          {!live && <p className="type-body-sm text-fg-muted">A quality engineer runs this step.</p>}
        </div>
      </StepPage>
    );
  }

  const n = f.factors.filter((x) => x.kind !== "person").length;
  const unit = f.counts?.unit ?? "part";
  const few = f.counts?.too_few ?? false;
  const confirmed = f.factors.filter((x) => x.decision === "confirmed").length;
  const undecided = f.factors.filter((x) => !x.decision).length;
  const decide = (x: Factor, decision: string) =>
    void run(`${x.id}-${decision}`, () => apiPost(`/ncrs/${ncr.id}/findings/${x.id}/decision`, { decision }));
  const groups: [string, Factor[]][] = [
    ["Why it happened", f.factors.filter((x) => x.group === "occurrence")],
    ["Why it wasn't caught", f.factors.filter((x) => x.group === "escape")],
  ];
  return (
    <StepPage
      ncr={ncr}
      shown={1}
      lead={n === 0 ? `Nothing sets the bad ${unit}s apart.` : few ? `${n} thing${n === 1 ? " is" : "s are"} different on the bad ${unit}s.` : `${n} thing${n === 1 ? " sets" : "s set"} the bad ${unit}s apart.`}
      rest={f.factors.length === 0 ? (f.ruled_out.some((r) => r.status === "not_proven") ? "Check what isn't proven, or add the cause yourself." : "Add the cause yourself.") : !live ? `${confirmed} confirmed.` : undecided ? `${undecided} left to decide.` : confirmed ? "All decided." : "Confirm at least one."}
      problem={problem}
      actions={
        live && (
          <>
            <button type="button" className={btn.ghost} onClick={rank} disabled={!!busy}>
              <Spin on={busy === "rank"} /> Rank again
            </button>
            <button type="button" className={btn.primary} onClick={() => void run("confirm", () => apiPost(`/ncrs/${ncr.id}/causes/confirm`), true)} disabled={!!busy || undecided > 0 || confirmed === 0}>
              <Spin on={busy === "confirm"} /> Write the 8D <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
            </button>
          </>
        )
      }
    >
      <Cols
        side={
          <>
            {(
              [
                ["Not proven", f.ruled_out.filter((r) => r.status === "not_proven")],
                ["Ruled out", f.ruled_out.filter((r) => r.status !== "not_proven")],
              ] as const
            ).map(
              ([title, rows]) =>
                rows.length > 0 && (
                  <Card key={title} title={title}>
                    <ul className="flex flex-col gap-4">
                      {rows.map((r) => (
                        <li key={r.key} className="flex flex-col gap-0.5">
                          <span className="type-body font-medium text-fg-primary">{r.label}</span>
                          <span className="type-body-sm text-fg-muted">{r.why}</span>
                        </li>
                      ))}
                    </ul>
                  </Card>
                ),
            )}
            {f.timeline.length > 0 && (
              <Card title="What changed on the line">
                <ol className="flex flex-col gap-4">
                  {f.timeline.map((t) => (
                    <li key={`${t.at}-${t.label}`} className="flex flex-col gap-0.5">
                      <span className="font-mono text-[12.5px] text-fg-muted">{dayTime(t.at, ncr.time_zone)}</span>
                      <span className="type-body text-fg-primary">{t.label}</span>
                    </li>
                  ))}
                </ol>
              </Card>
            )}
          </>
        }
      >
        {n === 0 && (
          <Calm title={`No factor separates the bad ${unit}s from the good ones`}>
            Check the plant data covers the range, then rank again. If the cause is something the data can&apos;t show, such as a lab result, add it below.
          </Calm>
        )}
        {few && n > 0 && (
          <Note tone="warning" title="Too few lots to rank the causes">
            With {num(f.counts!.returned)} affected and {num(f.counts!.good)} good {f.counts!.good === 1 ? "lot" : "lots"}, a difference can be chance. Check each one on the line before you confirm it.
          </Note>
        )}
        {groups.map(
          ([title, factors]) =>
            factors.length > 0 && (
              <Group key={title} title={title}>
                <div className="qi-card fl-list">
                  {factors.map((x) => (
                    <FactorRow key={x.id} x={x} live={live} busy={!!busy} decide={decide} />
                  ))}
                </div>
              </Group>
            ),
        )}
        {live &&
          (adding ? (
            <NewCause ncrId={ncr.id} onDone={() => setAdding(false)} />
          ) : (
            <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setAdding(true)}>
              Add a cause yourself
            </button>
          ))}
        <SupplierCard ncr={ncr} canMark={canMarkSupplier} />
        {f.counts && f.computed_at && (
          <p className="type-body-sm text-fg-muted">
            {num(f.counts.returned)} affected and {num(f.counts.bad - f.counts.returned)} in-house rejects compared with {num(f.counts.good)} good {unit}s. {few ? "Compared" : "Ranked"} {dayTime(f.computed_at, ncr.time_zone)}.
          </p>
        )}
      </Cols>
    </StepPage>
  );
}

/** A cause the plant data can't show. It sits with the ranked ones, marked as a person's. */
export function NewCause({ ncrId, onDone }: { ncrId: string; onDone: () => void }) {
  const { busy, problem, run } = useAct();
  const [group, setGroup] = useState("occurrence");
  const [title, setTitle] = useState("");
  const [why, setWhy] = useState("");
  const label = "flex min-w-0 flex-col gap-2 type-caption text-fg-secondary";
  return (
    <Card title="Add a cause yourself">
      <div className="grid gap-5 sm:grid-cols-[200px_minmax(0,1fr)]">
        <label className={label}>
          It explains
          <select value={group} onChange={(e) => setGroup(e.target.value)} className="pt-field type-body">
            <option value="occurrence">Why it happened</option>
            <option value="escape">Why it wasn&apos;t caught</option>
          </select>
        </label>
        <label className={label}>
          The cause
          <input autoFocus value={title} onChange={(e) => setTitle(e.target.value)} maxLength={200} placeholder="e.g. Wrong coolant mix at ST20" className="pt-field type-body" />
        </label>
        <label className={`${label} sm:col-span-2`}>
          How you know
          <textarea value={why} onChange={(e) => setWhy(e.target.value)} rows={3} maxLength={1000} placeholder="e.g. Lab report 221 shows 2% concentration, the limit is 5%" className="pt-field type-body" />
        </label>
      </div>
      <Problem text={problem} />
      <div className="flex justify-end gap-3 pt-1">
        <button type="button" className={btn.ghostSm} onClick={onDone} disabled={!!busy}>
          Cancel
        </button>
        <button
          type="button"
          className={btn.primarySm}
          disabled={!!busy || title.trim().length < 3 || why.trim().length < 10}
          onClick={() => void run("add", () => apiPost(`/ncrs/${ncrId}/findings/causes`, { group, label: title, why })).then((ok) => ok && onDone())}
        >
          <Spin on={busy === "add"} /> Add
        </button>
      </div>
    </Card>
  );
}

export function FactorRow({ x, live, busy, decide }: { x: Factor; live: boolean; busy: boolean; decide: (x: Factor, d: string) => void }) {
  return (
    <article className={`flex flex-col gap-4 p-7 ${x.decision === "dismissed" ? "opacity-60" : ""}`}>
      <div className="flex items-start justify-between gap-6">
        <div className="flex min-w-0 flex-col gap-1.5">
          <h3 className="fl-h3 text-fg-primary">{x.label}</h3>
          {x.why && <p className="type-body text-fg-secondary">{x.why}</p>}
        </div>
        {x.kind !== "person" && x.score !== null && <Score value={x.score} />}
      </div>
      <div className="flex flex-wrap items-start justify-between gap-3">
        {x.evidence.length > 0 ? (
          <details className="group min-w-0 flex-1">
            <summary className="inline-flex min-h-11 cursor-pointer list-none items-center gap-2 [&::-webkit-details-marker]:hidden">
              <Source>
                {(TABLE_LABEL[x.evidence[0]!.table] ?? x.evidence[0]!.table)} · {x.evidence.length === 1 ? `row ${num(x.evidence[0]!.source_row)}` : `${num(x.evidence.length)} rows shown`}
              </Source>
              <ChevronDown aria-hidden size={15} className="text-fg-muted duration-fast group-open:rotate-180" />
              <span className="sr-only">Show the evidence</span>
            </summary>
            <ul className="mt-2 flex flex-col gap-2.5">
              {x.evidence.map((e) => (
                <li key={e.id} className="flex flex-wrap items-baseline gap-2.5 type-body-sm text-fg-secondary">
                  <Source>row {num(e.source_row)}</Source>
                  <span className="min-w-0">{e.summary}</span>
                </li>
              ))}
            </ul>
          </details>
        ) : x.kind === "person" ? (
          <ByHand who={x.by} />
        ) : (
          <span />
        )}
        <div className="flex items-center gap-2.5">
          {x.decision === "confirmed" && (
            <Tag tone="success" dot>
              Confirmed cause
            </Tag>
          )}
          {x.decision === "dismissed" && <Tag>Dismissed</Tag>}
          {live &&
            (x.decision ? (
              <button type="button" className={btn.ghostSm} disabled={busy} onClick={() => decide(x, "")}>
                Undo
              </button>
            ) : (
              <>
                <button type="button" className={btn.ghostSm} disabled={busy} onClick={() => decide(x, "dismissed")}>
                  Dismiss
                </button>
                <button type="button" className={btn.ghostSm} disabled={busy} onClick={() => decide(x, "confirmed")}>
                  Confirm
                </button>
              </>
            ))}
        </div>
      </div>
    </article>
  );
}

/** How strongly a factor separates bad from good: share of affected parts minus share of good. */
function Score({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  const word = value >= 0.6 ? "Strong" : value >= 0.4 ? "Clear" : "Weak";
  return (
    <span className="flex w-[110px] shrink-0 flex-col items-end gap-2.5 pt-1" title="Share of affected parts with it, minus share of good parts with it">
      <span className="type-caption text-fg-secondary tnum">
        {word} · {pct} pts
      </span>
      <span aria-hidden className="h-1.5 w-full overflow-hidden rounded-full bg-sunken">
        <span className="block h-full rounded-full bg-accent-bg" style={{ width: `${Math.max(4, pct)}%` }} />
      </span>
    </span>
  );
}

/* ---- Step 3 · Write 8D ---------------------------------------------------------------------- */

/** The rows of the section list. D5 and D6 are one: both are written from the actions list. */
const itemCode = (id: string) => (id === "D5" ? "D5 · D6" : id);
const itemTitle = (id: string) => (id === "D5" ? "Actions and checks" : (SECTION_TITLES[id] ?? id));

function SectionList({ open, onOpen, right }: { open: string | null; onOpen: (id: string) => void; right: (id: string) => ReactNode }) {
  return (
    <nav aria-label="8D sections" className="qi-card">
      <ul className="fl-list">
        {WRITE_ITEMS.map((id) => (
          <li key={id}>
            <button
              type="button"
              onClick={() => onOpen(id)}
              aria-current={open === id ? "true" : undefined}
              className={`flex min-h-[52px] w-full items-center gap-4 px-5 py-2.5 text-left duration-fast ${open === id ? "bg-accent-subtle" : "hover:bg-sunken"}`}
            >
              <span className={`w-14 shrink-0 font-mono text-[12.5px] ${open === id ? "text-accent-fg" : "text-fg-muted"}`}>{itemCode(id)}</span>
              <span className={`min-w-0 flex-1 type-body ${open === id ? "font-semibold text-fg-primary" : "text-fg-primary"}`}>{itemTitle(id)}</span>
              {right(id)}
            </button>
          </li>
        ))}
      </ul>
    </nav>
  );
}

export function Write8D({ ncr, canAct }: { ncr: NcrDetail; canAct: boolean }) {
  const { busy, problem, run } = useAct();
  const [picked, setPicked] = useState<string | null>(null);
  const live = ncr.status === "drafting" && canAct;
  const isDone = (id: string) => isWritten(ncr, id);
  const actionsDone = isDone("D5");
  const todo = WRITE_ITEMS.filter((id) => !isDone(id));
  const done = writtenCount(ncr);
  // With nothing picked, the first section still to do is open, so accepting one moves on.
  const open = picked ?? todo[0] ?? "D1";
  const back = Boolean(ncr.review_note) && ncr.status === "drafting";
  const past = ncr.status !== "drafting";

  return (
    <StepPage
      ncr={ncr}
      shown={2}
      lead={past ? "The 8D is written." : back ? "Your 8D came back." : `${done} of 8 sections ${done === 1 ? "is" : "are"} done.`}
      rest={past ? "You can read it here." : back ? "Make the change, then send it again." : todo[0] ? `Next: ${itemTitle(todo[0]).toLowerCase()}.` : "Ready for approval."}
      problem={problem}
      actions={
        live && (
          <button type="button" className={btn.primary} onClick={() => void run("submit", () => apiPost(`/ncrs/${ncr.id}/submit`), true)} disabled={!!busy || todo.length > 0 || ncr.approvers.length === 0}>
            <Spin on={busy === "submit"} /> {back ? "Send again" : "Send for approval"}
          </button>
        )
      }
    >
      {back && (
        <Note tone="warning" title="Note from the quality head">
          {ncr.review_note}
        </Note>
      )}
      <Cols
        side={
          <>
            <SectionList
              open={open}
              onOpen={setPicked}
              right={(id) => (
                <span className={`type-caption ${isDone(id) ? "text-success-fg" : open === id ? "text-accent-fg" : "text-fg-muted"}`}>
                  {isDone(id) ? "Done" : sectionOf(ncr, id)?.text ? "To accept" : "To write"}
                </span>
              )}
            />
            {live &&
              (ncr.approvers.length ? (
                <p className="px-1 type-body-sm text-fg-muted">Goes to {ncr.approvers.join(" or ")} when you send it.</p>
              ) : (
                <Note tone="warning" title="No one can approve this 8D yet">
                  Ask your plant admin to add a quality head.
                </Note>
              ))}
          </>
        }
      >
        {open === "D5" ? (
          <ActionsCard ncr={ncr} live={live} onTouch={() => setPicked("D5")} onNext={actionsDone && picked === "D5" && todo.length > 0 ? () => setPicked(null) : undefined} />
        ) : (
          <SectionCard key={open} id={open} ncr={ncr} section={sectionOf(ncr, open)} live={live} onSaved={() => setPicked(null)} />
        )}
      </Cols>
    </StepPage>
  );
}

function SectionCard({ id, ncr, section, live, onSaved }: { id: string; ncr: NcrDetail; section?: Section; live: boolean; onSaved: () => void }) {
  const { busy, problem, run } = useAct();
  const [editing, setEditing] = useState(false);
  const said = section?.body ?? section?.text ?? "";
  const [text, setText] = useState(said);
  const [whys, setWhys] = useState<WhyRows>(() => emptyWhys(section?.whys));
  const isAi = AI_SECTIONS.includes(id);
  const fromAi = Boolean(section && (section.source === "ai" || section.source === "ai_edited"));
  const aiDraft = fromAi && Boolean(section?.sentences);
  const drafting = busy === "draft";
  const save = (body?: string) =>
    void run("save", () => apiPut(`/ncrs/${ncr.id}/report/${id}`, { text: body ?? null, accept: true, ...(id === "D4" && body !== undefined ? { whys: filledWhys(whys) } : {}) })).then((ok) => {
      if (ok) {
        setEditing(false);
        onSaved();
      }
    });
  const draft = () => void run("draft", () => apiPost(`/ncrs/${ncr.id}/report/${id}/draft`));
  const showEditor = live && !drafting && (editing || (!section?.text && !(isAi && ncr.ai_available)));
  const typed = section?.text ? ncr.entered_by[id] : undefined;
  // "From containment" would say the same as the by-hand mark.
  const src = section?.text && !(typed !== undefined && section.source === "code") ? SOURCE[section.source] : null;
  const sources = Object.keys(section?.sources ?? {}).length;

  return (
    <section aria-labelledby={`sec-${id}`} aria-busy={drafting || undefined} className="qi-card flex flex-col gap-7 p-8" data-ai={drafting || (fromAi && !section?.accepted) || (isAi && !section?.text && ncr.ai_available) ? "" : undefined}>
      <header className="flex flex-wrap items-center gap-3">
        <h2 id={`sec-${id}`} className="pt-h2 text-fg-primary">
          {SECTION_TITLES[id]}
        </h2>
        {drafting ? <Tag tone="ai">AI is drafting</Tag> : src && <Tag tone={src.tone}>{src.label}</Tag>}
        {!drafting && typed !== undefined && <ByHand who={typed} />}
        {!drafting && section?.accepted && section.source !== "code" && (
          <Tag tone="success" dot>
            Accepted
          </Tag>
        )}
        {aiDraft && sources > 0 && !drafting && (
          <span className="ml-auto type-caption text-fg-muted">
            {sources} source{sources === 1 ? "" : "s"}
          </span>
        )}
      </header>

      {drafting ? (
        <div className="flex flex-col">
          <Loader ai text="Drafting" />
          <p className="text-center type-body-sm text-fg-muted">This can take a minute. It only uses the causes you confirmed and {ncr.by_hand ? "what you entered" : "your plant data"}.</p>
        </div>
      ) : showEditor ? (
        <div className="flex flex-col gap-3">
          <label htmlFor={`txt-${id}`} className="type-body-sm text-fg-secondary">
            {SECTION_HINT[id] ?? "Write this section."}
          </label>
          <textarea id={`txt-${id}`} rows={id === "D4" ? 8 : 7} value={text} onChange={(e) => setText(e.target.value)} className="pt-field" maxLength={12000} />
          {id === "D4" && <WhyEditor rows={whys} onChange={setWhys} />}
          {isAi && !ncr.ai_available && <p className="type-body-sm text-fg-muted">AI drafting is off in this workspace. Your confirmed causes are in Find cause.</p>}
        </div>
      ) : !section?.text ? (
        <p className="type-body text-fg-secondary">
          {!live
            ? "Not written yet."
            : id === "D4"
              ? "The AI can draft this from the causes you confirmed: why it happened, why it wasn't caught, and what was ruled out. You check it before it counts."
              : "The AI can draft this from the complaint, the suspect range and the containment. You check it before it counts."}
        </p>
      ) : (
        <>
          {aiDraft && section.source === "ai" ? <AiBody section={section} /> : <p className="max-w-[72ch] whitespace-pre-line type-body text-fg-primary">{said}</p>}
          {!(aiDraft && section.source === "ai") && <WhyList section={section} />}
          {section.sources && <Sources section={section} />}
          {section.gaps && section.gaps.length > 0 && (
            <Note tone="warning" title="Still to check">
              <ul className={section.gaps.length > 1 ? "list-disc pl-5" : ""}>
                {section.gaps.map((g) => (
                  <li key={g}>{g}</li>
                ))}
              </ul>
            </Note>
          )}
          {section.removed && section.removed.length > 0 && (
            <details className="type-body-sm text-fg-muted">
              <summary className="inline-flex min-h-11 cursor-pointer items-center">
                {section.removed.length} sentence{section.removed.length === 1 ? "" : "s"} removed: no source backed {section.removed.length === 1 ? "it" : "them"}
              </summary>
              <ul className="mt-1 flex flex-col gap-1.5">
                {section.removed.map((r) => (
                  <li key={r.text}>
                    <span className="line-through">{r.text}</span> ({r.reason})
                  </li>
                ))}
              </ul>
            </details>
          )}
        </>
      )}

      {!drafting && !showEditor && PHOTO_SECTIONS.includes(id) && <Photos ncr={ncr} section={id as PhotoSection} live={live} />}

      <Problem text={problem} />

      {live && !drafting && (
        <div className="flex flex-wrap items-center gap-3">
          <span className="min-w-0 flex-1 type-body-sm text-fg-muted">
            {aiDraft && !section?.accepted && !showEditor
              ? "It doesn't count until you accept it."
              : aiDraft && !showEditor && section?.drafted_at
                ? `${section.model} · ${dayTime(section.drafted_at, ncr.time_zone)}`
                : ""}
          </span>
          {showEditor ? (
            <>
              {(editing || section?.text) && (
                <button type="button" className={btn.ghostSm} onClick={() => setEditing(false)}>
                  Cancel
                </button>
              )}
              <button type="button" className={btn.primarySm} onClick={() => save(text)} disabled={!!busy || !text.trim() || (id === "D4" && unfinished(whys))}>
                <Spin on={busy === "save"} /> Save
              </button>
            </>
          ) : !section?.text ? (
            <>
              <button type="button" className={btn.ghostSm} onClick={() => setEditing(true)}>
                Write it myself
              </button>
              <button type="button" className={btn.primarySm} onClick={draft} disabled={!!busy}>
                Draft with AI
              </button>
            </>
          ) : (
            <>
              {isAi && ncr.ai_available && (
                <button type="button" className={btn.ghostSm} onClick={draft} disabled={!!busy}>
                  Draft again
                </button>
              )}
              <button
                type="button"
                className={btn.ghostSm}
                onClick={() => {
                  setText(said);
                  setWhys(emptyWhys(section.whys));
                  setEditing(true);
                }}
              >
                Edit
              </button>
              {!section.accepted && (
                <button type="button" className={btn.primarySm} onClick={() => save()} disabled={!!busy}>
                  <Spin on={busy === "save"} /> Accept
                </button>
              )}
            </>
          )}
        </div>
      )}
    </section>
  );
}

const PARTS: [string, string][] = [
  ["occurrence", "Why it happened"],
  ["escape", "Why it wasn't caught"],
  ["ruled_out", "Ruled out"],
];

function AiBody({ section }: { section: Section }) {
  const texts = section.sources ?? {};
  const chips = (cites: string[]) => (
    <span className="flex flex-wrap gap-2">
      {cites.map((c) => (
        <Source key={c} title={texts[c]}>
          {c}
        </Source>
      ))}
    </span>
  );
  const sentences = section.sentences ?? [];
  const grouped = sentences.some((s) => s.part);
  return (
    <div className="flex flex-col gap-7">
      {(grouped ? PARTS : [["", ""]]).map(([key, head]) => {
        const ss = grouped ? sentences.filter((s) => s.part === key) : sentences;
        const ws = (section.whys ?? []).filter((w) => w.part === key);
        if (!ss.length && !ws.length) return null;
        return (
          <div key={key || "all"} className="flex max-w-[72ch] flex-col gap-4">
            {head && <h3 className="type-label text-fg-muted">{head}</h3>}
            {ss.map((s, i) => (
              <div key={i} className="flex flex-col gap-2">
                <p className="type-body text-fg-primary">{s.text}</p>
                {chips(s.cites)}
              </div>
            ))}
            {ws.length > 0 && (
              <ol className="flex flex-col gap-3 border-l-2 border-ai-border pl-4">
                {ws.map((w, i) => (
                  <li key={i} className="flex flex-col gap-1.5 type-body-sm text-fg-secondary">
                    <span>
                      <span className="font-medium text-fg-primary">Why {i + 1}:</span> {w.why} → {w.because}
                    </span>
                    {chips(w.cites)}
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

/** D5 + D6 as one list: each action with its owner, due date and how we'll know it worked.
 *  The D5 and D6 text in the report is built from this list, so nothing is typed twice. */
function ActionsCard({ ncr, live, onTouch, onNext }: { ncr: NcrDetail; live: boolean; onTouch: () => void; onNext?: () => void }) {
  const { busy, problem, run } = useAct();
  return (
    <div className="flex flex-col gap-6">
      {ncr.actions.length > 0 && (
        <ul className="qi-card fl-list">
          {ncr.actions.map((a) => (
            <li key={a.id} className="flex items-center gap-5 px-7 py-6">
              <div className="flex min-w-0 flex-1 flex-col gap-1.5">
                <span className="flex flex-wrap items-center gap-3 type-body font-semibold text-fg-primary">
                  {a.title} <KindTag kind={a.kind} />
                </span>
                <span className="type-body-sm text-fg-secondary">
                  {a.owner} · due {dueDay(a.due_on)}
                </span>
                <span className={`type-body-sm ${a.check ? "text-fg-muted" : "text-warning-fg"}`}>Check: {a.check ?? "not set yet"}</span>
              </div>
              {live && (
                <button
                  type="button"
                  aria-label={`Remove ${a.title}`}
                  className={btn.ghostSm}
                  disabled={!!busy}
                  onClick={() => {
                    onTouch();
                    void run(`rm-${a.id}`, () => apiDelete(`/ncrs/${ncr.id}/actions/${a.id}`));
                  }}
                >
                  Remove
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
      <Problem text={problem} />
      {live ? (
        <>
          <NewAction ncrId={ncr.id} needCheck onAdded={onTouch} title={ncr.actions.length ? "Add an action" : "Add the fix for the main cause"} />
          {onNext && (
            <button type="button" className={`${btn.ghostSm} self-end`} onClick={onNext}>
              Next section <ArrowRight aria-hidden size={15} strokeWidth={2} className="pt-arrow" />
            </button>
          )}
        </>
      ) : (
        ncr.actions.length === 0 && <Calm title="No actions yet">A quality engineer adds them.</Calm>
      )}
    </div>
  );
}

function NewAction({ ncrId, needCheck = false, title: heading, onAdded, onCancel }: { ncrId: string; needCheck?: boolean; title: string; onAdded?: () => void; onCancel?: () => void }) {
  const { busy, problem, run } = useAct();
  const [kind, setKind] = useState<"corrective" | "preventive">("corrective");
  const [title, setTitle] = useState("");
  const [owner, setOwner] = useState("");
  const [email, setEmail] = useState("");
  const [due, setDue] = useState("");
  const [check, setCheck] = useState("");
  const label = "flex min-w-0 flex-col gap-2 type-caption text-fg-secondary";
  async function add() {
    onAdded?.();
    const ok = await run("add", () => apiPost(`/ncrs/${ncrId}/actions`, { kind, title, owner, owner_email: email.trim() || null, due_on: due, check: check.trim() || null }));
    if (ok) {
      setTitle("");
      setOwner("");
      setEmail("");
      setDue("");
      setCheck("");
      onCancel?.();
    }
  }
  return (
    <Card title={heading}>
      <div className="grid gap-5 sm:grid-cols-3">
        <label className={`${label} sm:col-span-3`}>
          What will be done
          <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Add a press force alarm on ST20" className="pt-field type-body" />
        </label>
        <label className={label}>
          Kind
          <select value={kind} onChange={(e) => setKind(e.target.value as "corrective" | "preventive")} className="pt-field type-body">
            <option value="corrective">Corrective</option>
            <option value="preventive">Preventive</option>
          </select>
        </label>
        <label className={label}>
          Owner
          <input value={owner} onChange={(e) => setOwner(e.target.value)} placeholder="Name or role" className="pt-field type-body" />
        </label>
        <label className={label}>
          Due
          <input type="date" value={due} onChange={(e) => setDue(e.target.value)} className="pt-field type-body" />
        </label>
        <label className={`${label} sm:col-span-3`}>
          Owner&apos;s email, for a reminder if it&apos;s late (optional)
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="name@company.com" className="pt-field type-body" maxLength={254} />
        </label>
        <label className={`${label} sm:col-span-3`}>
          How you&apos;ll check it worked{needCheck ? "" : " (optional)"}
          <input value={check} onChange={(e) => setCheck(e.target.value)} placeholder="e.g. first 500 parts all between 160 and 190 kN" className="pt-field type-body" maxLength={500} />
        </label>
      </div>
      <Problem text={problem} />
      <div className="flex flex-wrap items-center gap-3 pt-1">
        <span className="min-w-0 flex-1 type-body-sm text-fg-muted">{needCheck ? "D5 and D6 in the report are written from this list." : ""}</span>
        {onCancel && (
          <button type="button" className={btn.ghostSm} onClick={onCancel}>
            Cancel
          </button>
        )}
        <button type="button" className={btn.primarySm} onClick={() => void add()} disabled={!!busy || title.trim().length < 3 || !owner.trim() || !due || (needCheck && check.trim().length < 3)}>
          <Spin on={busy === "add"} /> Add
        </button>
      </div>
    </Card>
  );
}

/* ---- Step 4 · Approve ----------------------------------------------------------------------- */

export function Approve({ ncr, canApprove, meId }: { ncr: NcrDetail; canApprove: boolean; meId: string }) {
  const { busy, problem, run } = useAct();
  const [returning, setReturning] = useState(false);
  const [note, setNote] = useState("");
  const [open, setOpen] = useState<string | null>(null);
  const live = ncr.status === "in_review";
  const own = ncr.people.submitted_by_id === meId;
  const decides = live && canApprove && !own;
  const sent = ncr.submitted_at ? dayTime(ncr.submitted_at, ncr.time_zone) : null;

  const list = (
    <SectionList
      open={open}
      onOpen={(id) => setOpen(open === id ? null : id)}
      right={(id) => {
        const s = sectionOf(ncr, id)?.source;
        return s === "ai" || s === "ai_edited" ? <Tag tone="ai">AI draft</Tag> : <span className="type-caption text-accent-fg">Read</span>;
      }}
    />
  );

  if (decides && returning)
    return (
      <StepPage
        ncr={ncr}
        shown={3}
        lead="What needs changing?"
        rest="The author sees your note."
        problem={problem}
        actions={
          <>
            <button type="button" className={btn.ghost} onClick={() => setReturning(false)} disabled={!!busy}>
              Cancel
            </button>
            <button type="button" className={btn.primary} disabled={!!busy || !note.trim()} onClick={() => void run("return", () => apiPost(`/ncrs/${ncr.id}/review`, { approve: false, note }), true)}>
              <Spin on={busy === "return"} /> Return to author
            </button>
          </>
        }
      >
        <Cols side={list}>
          <label className="qi-card flex flex-col gap-3 p-8 type-caption text-fg-secondary">
            Your note
            <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={6} autoFocus maxLength={2000} placeholder="Say which section, and what is missing" className="pt-field type-body" />
          </label>
          {open && <OpenSection ncr={ncr} id={open} onClose={() => setOpen(null)} closeLabel="Close section" />}
        </Cols>
      </StepPage>
    );

  return (
    <StepPage
      ncr={ncr}
      shown={3}
      lead={decides ? "This 8D needs your approval." : live ? (own ? "Your 8D is with the quality head." : "This 8D is with the quality head.") : ncr.approved_at ? "This 8D is approved." : "Not sent yet."}
      rest={decides ? (sent ? `Sent ${sent}.` : undefined) : live ? "Nothing to do." : ncr.approved_at ? `${dayTime(ncr.approved_at, ncr.time_zone)}.` : undefined}
      problem={problem}
      actions={
        decides ? (
          <>
            <button type="button" className={btn.ghost} onClick={() => setReturning(true)} disabled={!!busy}>
              Return it
            </button>
            <button type="button" className={btn.primary} onClick={() => void run("approve", () => apiPost(`/ncrs/${ncr.id}/review`, { approve: true }), true)} disabled={!!busy}>
              <Spin on={busy === "approve"} /> Approve 8D
            </button>
          </>
        ) : (
          <Link href={`/ncrs/${ncr.id}/report`} transitionTypes={["nav-forward"]} className={btn.ghost}>
            Read the 8D <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </Link>
        )
      }
    >
      <Cols
        side={
          <>
            {list}
            {live && !decides && (
              <Card title="What happens next">
                <p className="type-body text-fg-secondary">If it&apos;s approved, the fixes can start. If it&apos;s returned, it comes back to the author with a note.</p>
              </Card>
            )}
            <p className="px-1 type-body-sm text-fg-muted">
              {sent && `Sent by ${ncr.people.submitted_by ?? "the author"}, ${sent}.`}
              {ncr.approved_at && ` Approved by ${ncr.people.approved_by ?? "the quality head"}.`}
            </p>
          </>
        }
      >
        {open ? <OpenSection ncr={ncr} id={open} onClose={() => setOpen(null)} /> : <Glance ncr={ncr} />}
      </Cols>
    </StepPage>
  );
}

function OpenSection({ ncr, id, onClose, closeLabel = "Back to the summary" }: { ncr: NcrDetail; id: string; onClose: () => void; closeLabel?: string }) {
  return (
    <div className="qi-card flex flex-col gap-8 p-8">
      <ReportSection ncr={ncr} id={id} />
      {id === "D5" && <ReportSection ncr={ncr} id="D6" />}
      <button type="button" className={`${btn.ghostSm} self-end`} onClick={onClose}>
        {closeLabel}
      </button>
    </div>
  );
}

/* ---- Step 5 · Act and close ----------------------------------------------------------------- */

const DAY_MS = 86_400_000;

export function ActClose({ ncr, canAct, canApprove }: { ncr: NcrDetail; canAct: boolean; canApprove: boolean }) {
  const { busy, problem, run } = useAct();
  const [adding, setAdding] = useState(false);
  const closed = ncr.status === "closed";
  const live = ncr.status === "approved";
  const unsorted = ncr.tasks.filter((t) => t.status !== "done").length;
  const total = ncr.actions.length;
  const open = ncr.actions.filter((a) => a.status !== "done");
  const next = open.map((a) => a.due_on).sort()[0];
  const late = open.filter((a) => a.due_on < today(ncr.time_zone)).length;
  const days = ncr.closed_at ? Math.max(1, Math.round((new Date(ncr.closed_at).getTime() - new Date(ncr.created_at).getTime()) / DAY_MS)) : null;
  const learned = sectionOf(ncr, "D8")?.text;
  return (
    <StepPage
      ncr={ncr}
      shown={4}
      lead={closed ? "This NCR is closed." : total ? `${total - open.length} of ${total} fix${total === 1 ? "" : "es"} ${total === 1 || total - open.length === 1 ? "is" : "are"} done.` : "No fixes are planned yet."}
      rest={
        closed ? (days ? `It took ${days} day${days === 1 ? "" : "s"}.` : undefined) : late ? `${late} ${late === 1 ? "is" : "are"} late.` : next ? `The next is due ${dueDay(next)}.` : total ? (unsorted ? "Containment is still open." : canApprove ? "Ready to close." : "The quality head closes it.") : "Add the first one."
      }
      problem={problem}
      actions={
        closed ? (
          <PdfLink id={ncr.id} primary />
        ) : (
          live &&
          canApprove && (
            <button type="button" className={btn.primary} onClick={() => void run("close", () => apiPost(`/ncrs/${ncr.id}/close`))} disabled={!!busy || open.length > 0 || total === 0 || unsorted > 0}>
              <Spin on={busy === "close"} /> Close the NCR
            </button>
          )
        )
      }
    >
      <Cols
        side={
          <>
            <Card title="The approved 8D">
              <p className="type-body text-fg-secondary">
                Approved by {ncr.people.approved_by ?? "the quality head"}
                {ncr.approved_at ? `, ${dayTime(ncr.approved_at, ncr.time_zone)}` : ""}.
              </p>
              <div className="flex flex-wrap gap-2">
                <Link href={`/ncrs/${ncr.id}/report`} transitionTypes={["nav-forward"]} className={btn.ghostSm}>
                  Read it
                </Link>
                {!closed && <PdfLink id={ncr.id} small />}
                <WordLink id={ncr.id} small />
                <FormLink id={ncr.id} small />
              </div>
            </Card>
            {closed && learned && (
              <Card title="What was learned">
                <p className="whitespace-pre-line type-body text-fg-secondary">{learned}</p>
              </Card>
            )}
          </>
        }
      >
        {live && unsorted > 0 && (
          <Note
            tone="warning"
            title={`${unsorted} containment task${unsorted === 1 ? " is" : "s are"} still open`}
            action={
              <Link href={`/ncrs/${ncr.id}?step=0`} className={btn.ghostSm}>
                See the tasks
              </Link>
            }
          >
            The suspect parts have to be sorted before this NCR can close.
          </Note>
        )}
        {total > 0 && (
          <ul className="qi-card fl-list">
            {ncr.actions.map((a) => (
              <ActionRow key={a.id} a={a} ncr={ncr} live={live && canAct} />
            ))}
          </ul>
        )}
        {live &&
          canAct &&
          (adding || total === 0 ? (
            <NewAction ncrId={ncr.id} title="Add an action" onCancel={total ? () => setAdding(false) : undefined} />
          ) : (
            <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setAdding(true)}>
              Add an action
            </button>
          ))}
        {total > 0 && (live || ncr.photos.some((p) => p.section === "D6")) && (
          <Card title="Photos of the fix">
            <Photos ncr={ncr} section="D6" live={live && canAct} />
          </Card>
        )}
      </Cols>
    </StepPage>
  );
}

function ActionRow({ a, ncr, live }: { a: CapaAction; ncr: NcrDetail; live: boolean }) {
  const { busy, problem, run } = useAct();
  const [finishing, setFinishing] = useState(false);
  const [evidence, setEvidence] = useState("");
  const done = a.status === "done";
  const late = !done && a.due_on < today(ncr.time_zone);
  return (
    <li className={`flex flex-col gap-5 px-7 py-6 ${finishing ? "bg-accent-subtle" : ""}`}>
      <div className="flex items-center justify-between gap-6">
        <div className="flex min-w-0 flex-col gap-1.5">
          <span className="type-body font-semibold text-fg-primary">{a.title}</span>
          <span className={`type-body-sm ${late ? "text-danger-fg" : "text-fg-secondary"}`}>
            {a.owner} · {done && a.done_at ? `done ${dayTime(a.done_at, ncr.time_zone)}` : `due ${dueDay(a.due_on)}${late ? ", late" : ""}`}
            {done && ncr.people[a.id] ? ` · ${ncr.people[a.id]}` : ""}
          </span>
          {(done ? a.evidence : a.check) && !finishing && (
            <span className="type-body-sm text-fg-muted">{done ? `Result: ${a.evidence}` : `Check planned: ${a.check}`}</span>
          )}
        </div>
        {done ? (
          <span className="flex shrink-0">
            <Tag tone="success">
              <CircleCheck aria-hidden size={13} /> Done
            </Tag>
          </span>
        ) : (
          live &&
          !finishing && (
            <button type="button" className={btn.ghostSm} onClick={() => setFinishing(true)}>
              Mark done
            </button>
          )
        )}
      </div>
      {finishing && !done && (
        <form
          className="flex flex-col gap-4"
          onSubmit={(e) => {
            e.preventDefault();
            void run("done", () => apiPost(`/ncrs/${ncr.id}/actions/${a.id}/done`, { evidence })).then((ok) => ok && setFinishing(false));
          }}
        >
          <label className="flex flex-col gap-2 type-caption text-fg-secondary">
            What was the result of the check?
            <input autoFocus value={evidence} onChange={(e) => setEvidence(e.target.value)} placeholder={a.check ?? "e.g. first 50 parts after the fix all in limit"} className="pt-field type-body" />
          </label>
          <div className="flex justify-end gap-3">
            <button type="button" className={btn.ghostSm} onClick={() => setFinishing(false)}>
              Cancel
            </button>
            <button type="submit" className={btn.primarySm} disabled={!!busy || evidence.trim().length < 3}>
              <Spin on={busy === "done"} /> Save result
            </button>
          </div>
        </form>
      )}
      <Problem text={problem} />
      {live && !done && !finishing && <ReminderEmail a={a} ncrId={ncr.id} />}
    </li>
  );
}

/** Who is emailed when this action is late. */
function ReminderEmail({ a, ncrId }: { a: CapaAction; ncrId: string }) {
  const { busy, problem, run } = useAct();
  const [draft, setDraft] = useState<string | null>(null);
  if (draft === null)
    return (
      <div className="-my-3 flex flex-wrap items-center gap-x-3 type-body-sm text-fg-muted">
        {a.owner_email ? `If late, remind ${a.owner_email}` : "No email, so no reminder"}
        <button type="button" className="min-h-11 font-medium text-accent-fg hover:underline" aria-label={`${a.owner_email ? "Change" : "Add"} the reminder email of ${a.title}`} onClick={() => setDraft(a.owner_email ?? "")}>
          {a.owner_email ? "Change" : "Add email"}
        </button>
      </div>
    );
  return (
    <form
      className="flex flex-col gap-3"
      onSubmit={(e) => {
        e.preventDefault();
        void run("email", () => apiPut(`/ncrs/${ncrId}/actions/${a.id}/email`, { email: draft.trim() || null })).then((ok) => ok && setDraft(null));
      }}
    >
      <div className="flex flex-wrap items-end gap-3">
        <label className="flex min-w-0 flex-1 flex-col gap-2 type-caption text-fg-secondary">
          Owner&apos;s email
          <input autoFocus type="email" value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="name@company.com" className="pt-field type-body" maxLength={254} />
        </label>
        <button type="submit" className={btn.primarySm} disabled={!!busy}>
          <Spin on={busy === "email"} /> Save
        </button>
        <button type="button" className={btn.ghostSm} onClick={() => setDraft(null)}>
          Cancel
        </button>
      </div>
      <Problem text={problem} />
    </form>
  );
}
