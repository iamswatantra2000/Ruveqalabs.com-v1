"use client";

import { ChevronDown, ChevronRight, CornerDownRight, Pencil } from "lucide-react";
import { type ReactNode, useEffect, useRef, useState } from "react";

import { LookUp } from "./look-up";
import { ListLink } from "./list-link";
import { wayOf } from "./picture";
import { Proof } from "./proof";
import { type Asked, daysOf, QUESTIONS, say } from "./questions";
import { offers, type Talking, type Turn } from "./talk";
import { Told } from "./told";
import { count } from "./ui";
import { btn } from "@/features/ncr/flow-ui";
import { Loader } from "@/features/portal/loader";
import type { AskAnswer, AskNext, AskQuestion, AskStart } from "@/lib/api/types";
import { dayMonth } from "@/lib/plant-time";

type Props = { turn: Turn; latest: boolean; plant: string; start: AskStart; talk: Talking };

/** One question in the Quality agent's panel, and its answer (Figma "Quality Intelligence · AI
 *  agent"): the sentence, one card, then one or two questions to ask next. */
export function Reply({ turn, latest, plant, start, talk }: Props) {
  const { text, asked, state } = turn;
  const me = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (!latest || !me.current) return;
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    me.current.closest(".agent-talk")?.scrollTo({ top: me.current.offsetTop - 8, behavior: still ? "auto" : "smooth" });
  }, [latest, state.is]);
  const busy = state.is === "reading" || state.is === "finding";
  const nexts: AskNext[] = state.is === "done" ? state.answer.next.filter((n) => !talk.off || n.question !== "quality") : state.is === "told" ? [...state.told.next] : state.is === "cant" ? [...state.next] : [];
  if (offers(turn)) nexts.push(...openers(start));
  return (
    <li ref={me} className="agent-turn">
      <p className="agent-mine pt-rise">
        <span className="sr-only">You asked: </span>
        {text}
      </p>
      <p role="status" className="agent-says pt-rise text-fg-primary">
        <Says turn={turn} />
      </p>
      {busy && (
        <div className="agent-card">
          <Loader ai text={state.is === "reading" ? "Reading your question" : "Searching your records"} />
        </div>
      )}
      {state.is === "done" && asked && <Answered answer={state.answer} turn={turn} asked={asked} plant={plant} start={start} talk={talk} />}
      {state.is === "told" && <Told told={state.told} busy={talk.busy} onPick={talk.pick} />}
      {state.is === "need" && asked && latest && (
        <div className="agent-card p-4">
          <LookUp asked={asked} start={start} busy={talk.busy} onLook={(said, next) => talk.change(turn.id, said, next)} />
        </div>
      )}
      {state.is === "failed" && (
        <button type="button" onClick={() => talk.again(turn)} className={`${btn.ghost} self-start`}>
          Try again
        </button>
      )}
      {latest && (
        <div className="flex flex-col items-start gap-2">
          {nexts.map((n) => (
            <NextUp key={n.text} next={n} busy={talk.busy} onPick={talk.pick} />
          ))}
          {(state.is === "cant" || state.is === "off") && <Six start={start} talk={talk} open={!nexts.length} />}
        </div>
      )}
    </li>
  );
}

function Says({ turn: { asked, about, state } }: { turn: Turn }) {
  const [lead, rest] = words();
  return (
    <>
      {whole(lead)} {rest && <span className="text-fg-muted">{whole(rest)}</span>}
    </>
  );
  function words(): [string, (string | null)?] {
    switch (state.is) {
      case "reading":
        return ["Reading your question"];
      case "finding":
        if (about) return ["Looking through your records"];
        return [asked?.value && asked.question !== "failures" ? `Following ${asked.value}` : "Looking up failures"];
      case "done":
        return [state.answer.lead, state.answer.rest];
      case "told":
        // An answer opens with its first sentence; "they don't say" comes whole, with what they do show.
        if (state.told.lines[0]) return [state.told.lines[0].text, state.told.status === "nothing" ? state.told.lines[1]?.text : undefined];
        return ["Your records don’t say.", state.told.next.length ? "These may help you look." : "Check the name or the number, or ask in other words."];
      case "need":
        return [state.what === "days" ? "For which days?" : asked ? QUESTIONS[asked.question].which : "Which one?"];
      case "off":
        return ["Typing is off right now.", "You can still pick a question."];
      case "failed":
        return ["The search didn’t finish."];
      case "talk":
        return [state.say[0] ?? "", state.say[1]];
      case "cant":
        return ["I can’t do that yet.", state.next.length ? "These may help you look." : "Here is what I can look up."];
    }
  }
}

/** Short numbers such as T-42 stay on one line: a browser would break them at the hyphen. */
function whole(text: string): ReactNode[] {
  return text.split(/(\S*\d\S*)/).map((w, i) => (w.includes("-") && w.length < 20 ? <span key={i} className="whitespace-nowrap">{w}</span> : w));
}

export function NextUp({ next, busy, onPick }: { next: AskNext; busy: boolean; onPick: (next: AskNext) => void }) {
  return (
    <button type="button" disabled={busy} onClick={() => onPick(next)} className="agent-next">
      <CornerDownRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-ai-solid" />
      <span className="min-w-0 break-words">{next.text}</span>
    </button>
  );
}

/** The six questions, for when a sentence won't do or AI is off. */
export function Six({ start, talk, open: first = false }: { start: AskStart; talk: Talking; open?: boolean }) {
  const [open, setOpen] = useState(first);
  const [picked, setPicked] = useState<AskQuestion | null>(null);
  if (!open) {
    return (
      <button type="button" onClick={() => setOpen(true)} className="agent-next">
        <CornerDownRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-ai-solid" />
        See all {start.examples.length === 6 ? "six " : ""}questions
      </button>
    );
  }
  if (picked) {
    return (
      <div className="agent-card w-full p-4">
        <LookUp asked={{ question: picked, value: "", from: "", to: "" }} start={start} busy={talk.busy} onLook={talk.choose} />
      </div>
    );
  }
  return (
    <ul className="agent-card w-full">
      {start.examples.map((x) => (
        <li key={x.question} className="border-t border-subtle first:border-t-0">
          <button type="button" onClick={() => setPicked(x.question)} className="agent-row flex min-h-13 w-full items-center justify-between gap-3 px-5 type-body-sm font-medium text-fg-primary">
            {QUESTIONS[x.question].title}
            <ChevronRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-fg-muted" />
          </button>
        </li>
      ))}
    </ul>
  );
}

type Open = { title: string; place?: string; defect?: string };

function Answered({ answer, turn, asked, plant, start, talk }: { answer: AskAnswer; turn: Turn; asked: Asked; plant: string; start: AskStart; talk: Talking }) {
  const way = answer.question === "history" ? wayOf(answer) : null;
  const drawn = Boolean(way || answer.group?.rows.length);
  const [open, setOpen] = useState<Open | "all" | null>(drawn ? null : "all");
  const [editing, setEditing] = useState(false);
  const pill = useRef<HTMLButtonElement>(null);
  const [table] = answer.tables;

  if (answer.status === "no_records") return null;
  if (answer.status === "not_found") {
    return (
      <div className="agent-card p-4">
        <LookUp asked={asked} start={start} busy={talk.busy} onLook={(said, next) => talk.change(turn.id, said, next)} />
      </div>
    );
  }
  const what = asked.question === "failures" ? "failed checks" : table?.title.toLowerCase();
  const all = asked.question === "history" ? "the records" : table?.total === 1 ? "the record" : `all ${count(table?.total ?? 0)} ${what}`;
  const onPart = asked.question === "history" || asked.question === "tool_changes" ? undefined : (n: string) => talk.choose(`Show ${n}`, { question: "history", value: n, from: "", to: "" });
  const label = start.examples.find((x) => x.question === asked.question)?.label;
  const defect = start.defects.find((d) => d.code === asked.value)?.name ?? asked.value;
  const looked = asked.question === "failures" ? [defect, daysOf(asked) || "All days"].filter(Boolean).join(", ") : [asked.question === "history" ? asked.value : `${label ?? ""} ${asked.value}`.trim(), daysOf(asked)].filter(Boolean).join(", ");
  const pick = (next: Open) => setOpen((now) => (now !== "all" && now?.title === next.title ? null : next));
  return (
    <>
      <div className="agent-card pt-rise relative">
        {way ? (
          <Way way={way} />
        ) : answer.group?.rows.length ? (
          asked.question === "failures" ? (
            <Defects rows={answer.group.rows} onPick={(r) => r.value && pick({ title: r.label, defect: r.value })} />
          ) : (
            <Branches answer={answer} kind={label ?? ""} onPick={(r) => r.value && pick({ title: r.label, place: r.value })} />
          )
        ) : null}
        {open && open !== "all" && table && (
          <>
            <p className="border-t border-subtle px-5 pt-4 pb-2 type-body-sm font-semibold text-fg-primary">{open.title}</p>
            <Proof key={open.title} plant={plant} asked={open.defect ? { ...asked, value: open.defect } : asked} place={open.place ?? (open.defect ? "" : undefined)} table={table} timeZone={answer.time_zone} onPart={onPart} />
          </>
        )}
        {open === "all" && answer.tables.map((t) => <Proof key={t.title} plant={plant} asked={asked} table={t} timeZone={answer.time_zone} onPart={onPart} />)}
        <div className="agent-foot">
          {table && drawn ? (
            <button type="button" aria-expanded={open === "all"} onClick={() => setOpen(open === "all" ? null : "all")} className="agent-link">
              {open === "all" ? "Hide" : "Show"} {open === "all" ? "the records" : all}
              <ChevronDown aria-hidden size={14} strokeWidth={2.25} className={open === "all" ? "rotate-180" : undefined} />
            </button>
          ) : (
            <span />
          )}
          <button ref={pill} type="button" aria-expanded={editing} aria-label={`Looked up: ${looked}. Change`} onClick={() => setEditing(!editing)} className="agent-pill">
            <span className="truncate">{looked}</span>
            <Pencil aria-hidden size={14} strokeWidth={2} className="shrink-0" />
          </button>
        </div>
        {editing && (
          <div
            className="agent-pop"
            onKeyDown={(e) => {
              if (e.key !== "Escape") return;
              e.stopPropagation();
              setEditing(false);
              pill.current?.focus();
            }}
          >
            <LookUp asked={asked} start={start} busy={talk.busy} onLook={(said, next) => talk.change(turn.id, said, next)} />
          </div>
        )}
      </div>
      {answer.note && <p className="type-caption text-fg-secondary">{answer.note}</p>}
      {table?.file && <ListLink plant={plant} asked={asked} />}
    </>
  );
}

type Row = NonNullable<AskAnswer["group"]>["rows"][number];
const TONE = { customer: "var(--accent-bg)", scrapped: "var(--danger-solid)", stock: "var(--fg-muted)" };
const HEAD = 56;
const STEP = 56;

/** Where the parts are, as a line that branches. The thickest branch holds the most parts. */
function Branches({ answer, kind, onPick }: { answer: AskAnswer; kind: string; onPick: (r: Row) => void }) {
  const rows = answer.group!.rows;
  const all = rows.reduce((n, r) => n + r.pieces, 0) || 1;
  const one = answer.tables[0]?.title === "Lots" ? "piece" : "part";
  const tone = (r: Row) => (r.meaning ? TONE[r.meaning] : "var(--fg-muted)");
  const at = (i: number) => HEAD + STEP * i + STEP / 2;
  return (
    <section aria-label={answer.group!.title} className="relative pb-3">
      <svg aria-hidden width="72" height={HEAD + STEP * rows.length} className="agent-lines absolute top-0 left-0">
        {rows
          .map((r, i) => (
            <g key={r.label} stroke={tone(r)} fill="none">
              <path d={`M30 35 V${at(i) - 12} Q30 ${at(i)} 42 ${at(i)} H52`} strokeWidth={Math.max(1.5, (r.pieces / all) * 5)} />
              <circle cx="58" cy={at(i)} r="5.5" strokeWidth="2.5" fill="var(--bg-surface)" />
            </g>
          ))
          .reverse()}
        <circle cx="30" cy="35" r="6" fill="var(--fg-primary)" />
      </svg>
      <p className="flex items-baseline justify-between gap-3 pt-[22px] pr-5 pl-14" style={{ height: HEAD }}>
        <span className="agent-num truncate text-fg-primary">{answer.value}</span>
        <span className="shrink-0 type-caption text-fg-secondary tnum">
          {kind}, {count(answer.pieces)} {one}
          {answer.pieces === 1 ? "" : "s"}
        </span>
      </p>
      <ul>
        {rows.map((r, i) => (
          <li key={`${r.label} ${r.value}`} style={{ height: STEP }}>
            <button type="button" disabled={!r.value} onClick={() => onPick(r)} className="agent-row flex h-full w-full items-center gap-3 pr-4 pl-20">
              <span className={`w-[76px] shrink-0 tnum text-fg-primary ${i === 0 ? "agent-big" : "agent-num"}`}>{count(r.pieces)}</span>
              <span className="min-w-0 flex-1">
                <span className="block truncate type-body-sm font-medium text-fg-primary">{r.label}</span>
                {r.detail && <span className="block truncate type-caption text-fg-secondary">{r.detail}</span>}
              </span>
              {r.value && <ChevronRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-fg-muted" />}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Failed parts by defect. */
function Defects({ rows, onPick }: { rows: Row[]; onPick: (r: Row) => void }) {
  const most = Math.max(...rows.map((r) => r.pieces), 1);
  return (
    <ul aria-label="By defect" className="py-2">
      {rows.map((r) => (
        <li key={`${r.label} ${r.value}`}>
          <button type="button" disabled={!r.value} onClick={() => onPick(r)} className="agent-row flex min-h-14 w-full items-center gap-3 py-2 pr-4 pl-5">
            <span className="min-w-0 flex-1">
              <span className="flex items-baseline justify-between gap-3">
                <span className="truncate type-body-sm font-medium text-fg-primary">{r.label}</span>
                <span className="agent-num text-fg-primary tnum">{count(r.pieces)}</span>
              </span>
              <span aria-hidden className="mt-1.5 block h-1.5 overflow-hidden rounded-full bg-sunken">
                <span className="chat-bar block h-full rounded-full bg-danger-solid" style={{ width: `${Math.max(2, (r.pieces / most) * 100)}%` }} />
              </span>
            </span>
            <ChevronRight aria-hidden size={16} strokeWidth={2} className={`shrink-0 text-fg-muted ${r.value ? "" : "invisible"}`} />
          </button>
        </li>
      ))}
    </ul>
  );
}

/** One part's way through its stations to where it is now. */
function Way({ way: { stops, used } }: { way: NonNullable<ReturnType<typeof wayOf>> }) {
  return (
    <section aria-label="How it was made" className="px-5 pt-5 pb-4">
      <ol>
        {stops.map((s, i) => (
          <li key={i} className="agent-stop" data-alert={s.alert || undefined} data-last={s.last || undefined}>
            <span className="type-body-sm leading-[22px] break-words text-fg-secondary">{s.name}</span>
            <span className="min-w-0">
              <span className={`agent-num block break-words ${s.alert ? "text-danger-fg" : "text-fg-primary"}`}>{s.value}</span>
              {!s.last &&
                s.more.map((m) => (
                  <span key={m} className={`block type-caption ${s.alert && m.startsWith("limit") ? "text-danger-fg" : "text-fg-secondary"}`}>
                    {m.startsWith("limit ") ? limit(s.value ?? "", m.slice(6)) : m}
                  </span>
                ))}
            </span>
            <span className="text-right type-caption leading-[22px] text-fg-muted tnum">{[s.at, s.tool].filter(Boolean).join(", ")}</span>
          </li>
        ))}
      </ol>
      {used.length > 0 && (
        <p className="flex flex-wrap gap-x-4 gap-y-1 pt-1 type-caption text-fg-muted">
          {used.map((r, i) => (
            <span key={i}>
              {r.cells.what}{" "}
              {r.cells.result ? (
                <span className={r.alert ? "text-danger-fg" : "text-fg-primary"}>
                  {r.cells.number} {r.cells.result.toLowerCase()}
                </span>
              ) : (
                <span className="text-fg-primary">{r.cells.number}</span>
              )}
            </span>
          ))}
        </p>
      )}
    </section>
  );
}

const limit = (value: string, at: string) => `${parseFloat(value.replace(/^[^\d-]*/, "")) < parseFloat(at) ? "Under" : "Over"} the limit of ${at}`;

/** What is always worth asking first. */
export const OPEN = "What is late or still open?";

/** The same starting points, as questions to ask next after a greeting. */
const openers = (start: AskStart): AskNext[] => [
  { text: OPEN, question: "quality", value: OPEN, from: null, to: null },
  ...starters(start).map(({ text, asked }) => ({ text, question: asked.question, value: asked.value, from: asked.from || null, to: asked.to || null })),
];

/** What to start from: the plant's newest lot, part and failures. */
export function starters(start: AskStart): { title: string; detail: string; question: AskQuestion; text: string; asked: Asked }[] {
  const title: Record<AskQuestion, string> = { lot_used: "Where did this lot go?", history: "What happened to this part?", failures: "Which parts failed?", tool_parts: "Which parts ran on this tool?", tool_changes: "When was the tool changed?", dispatch: "What was on this note?" };
  return (Object.keys(title) as AskQuestion[])
    .flatMap((q) => start.examples.filter((x) => x.question === q))
    .slice(0, 2)
    .map((x) => {
      const day = x.question === "failures" ? x.value : "";
      const asked = { question: x.question, value: day ? "" : x.value, from: day, to: day };
      return { title: title[x.question], detail: day ? dayMonth(day) : x.value || "All days", question: x.question, text: say(asked), asked };
    });
}
