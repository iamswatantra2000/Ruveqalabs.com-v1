"use client";

import { Check, Package, Repeat, Route, TriangleAlert, Truck, Wrench, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { type FormEvent, type ReactNode, useEffect, useEffectEvent, useRef, useState } from "react";

import { Picture } from "./picture";
import { type Asked, query, QUESTIONS } from "./questions";
import { Records } from "./records";
import { Send, takeWaiting } from "./shortcut";
import { Tracer } from "./tracer";
import { count, dataRange } from "./ui";
import { btn, Spin } from "@/features/ncr/flow-ui";
import { apiGetClient, apiPost } from "@/lib/api/client";
import { ApiError, type AskAnswer, type AskQuestion, type AskRead, type AskStart } from "@/lib/api/types";
import { dayMonth } from "@/lib/plant-time";

const ICONS: Record<AskQuestion, LucideIcon> = { lot_used: Package, history: Route, tool_parts: Wrench, tool_changes: Repeat, failures: TriangleAlert, dispatch: Truck };

type State =
  | { is: "reading" }
  | { is: "finding" }
  | { is: "done"; answer: AskAnswer }
  | { is: "need"; what: "value" | "days" }
  | { is: "cant" }
  | { is: "off" }
  | { is: "failed" };
/** One thing typed or picked, and what came of it. `asked`: how it was read. */
type Turn = { id: number; text: string; asked?: Asked; state: State };

/** Kept while the app is open, so Back from "Change" finds the chat again. Never stored: a plant
 *  computer is shared, so a reload or another person starts clean. */
let kept: { key: string; turns: Turn[] } | undefined;

/** The Traceability chat (Figma "Traceability chat, hi-fi"). A typed question is read as one of
 *  the six by AI (POST /ask/read); the answer comes from the same search as the question pages. */
export function Chat({ plant, person, start }: { plant: string; person: string; start: AskStart }) {
  const key = `${person} ${plant}`;
  const [turns, setTurns] = useState<Turn[]>(() => (kept?.key === key ? kept.turns : []));
  const [off, setOff] = useState(!start.typing);
  const box = useRef<HTMLInputElement>(null);
  const chat = useRef(0); // a new chat: answers still on their way to the old one are dropped
  const busy = turns.some((t) => t.state.is === "reading" || t.state.is === "finding");

  useEffect(() => {
    if (!busy) kept = { key, turns };
  }, [busy, key, turns]);

  function set(id: number, next: Partial<Turn>) {
    setTurns((now) => now.map((t) => (t.id === id ? { ...t, ...next } : t)));
  }
  async function find(id: number, asked: Asked) {
    const mine = chat.current;
    set(id, { asked, state: { is: "finding" } });
    let state: State;
    try {
      state = { is: "done", answer: await apiGetClient<AskAnswer>(`/ask/answer?${query(plant, asked)}`) };
    } catch {
      state = { is: "failed" };
    }
    if (mine !== chat.current) return;
    set(id, { state, ...(state.is === "done" && { asked: { ...asked, value: state.answer.value } }) });
  }
  async function read(id: number, text: string, last: Asked | undefined) {
    const mine = chat.current;
    set(id, { asked: undefined, state: { is: "reading" } });
    try {
      const r = await apiPost<AskRead>("/ask/read", { plant_id: plant, text, last: last && { ...last, from: last.from || null, to: last.to || null } });
      if (mine !== chat.current) return;
      if (!r.question) return set(id, { state: { is: "cant" } });
      const asked = { question: r.question, value: r.value, from: r.from ?? "", to: r.to ?? "" };
      if (r.need) return set(id, { asked, state: { is: "need", what: r.need } });
      await find(id, asked);
    } catch (err) {
      if (mine !== chat.current) return;
      const closed = err instanceof ApiError && (err.code === "ai_unavailable" || err.code === "ai_cap_reached");
      if (closed) setOff(true);
      set(id, { state: { is: closed ? "off" : "failed" } });
    }
  }
  function add(text: string): number {
    const id = (turns.at(-1)?.id ?? 0) + 1;
    setTurns((now) => [...now, { id, text, state: { is: "reading" } }]);
    return id;
  }
  /** The question a new one can follow on from. */
  const before = (id: number) => turns.filter((t) => t.id < id && t.asked).at(-1)?.asked;

  function ask(text: string) {
    const id = add(text);
    void read(id, text, before(id));
  }
  const arrive = useEffectEvent(() => {
    const text = takeWaiting();
    if (text) ask(text);
  });
  useEffect(() => {
    const soon = setTimeout(() => arrive());
    return () => clearTimeout(soon);
  }, []);

  function send(e: FormEvent) {
    e.preventDefault();
    const text = box.current?.value.trim();
    if (!text || busy) return;
    box.current!.value = "";
    ask(text);
  }
  function again(t: Turn) {
    void (t.asked ? find(t.id, t.asked) : read(t.id, t.text, before(t.id)));
  }
  function choose(text: string, asked: Asked) {
    if (!busy) void find(add(text), asked);
  }
  function fresh() {
    chat.current++;
    kept = undefined;
    setTurns([]);
  }

  const kind = (q: AskQuestion) => start.examples.find((x) => x.question === q)?.label ?? "";
  const picks = <Picks plant={plant} questions={start.examples.map((x) => x.question)} />;
  const range = dataRange(start);

  if (!turns.length) {
    const lot = start.examples.find((x) => x.question === "lot_used");
    const like = lot ? `Where did ${lot.value} go?` : "Type a question";
    return (
      <div className="flex flex-col items-center text-center">
        <div className="pt-rise">
          <Tracer size="large" />
        </div>
        <h1 className="pt-h1 pt-rise mt-6 text-fg-primary">What do you want to trace?</h1>
        <p className="pt-rise mt-2.5 type-body text-fg-secondary">{off ? "Typing is off right now. You can still pick a question." : "Ask about a lot, a part, a tool or a dispatch note."}</p>
        {!off && (
          <form onSubmit={send} className="chat-box chat-box-tall pt-rise pt-rise-2 mt-9 w-full max-w-[760px] text-left">
            <input ref={box} aria-label="Your question" placeholder={like} maxLength={300} autoComplete="off" autoFocus className="chat-input" />
            <div className="flex items-center justify-between gap-4">
              <p className="pt-eyebrow text-fg-muted">{range}</p>
              <Send />
            </div>
          </form>
        )}
        <div className="pt-rise pt-rise-3 mt-9 flex flex-col items-center gap-4">
          {!off && <p className="pt-eyebrow text-fg-muted">Or pick a question</p>}
          {picks}
        </div>
      </div>
    );
  }
  return (
    <div className="chat">
      <div className="flex items-center justify-between gap-4">
        <h1 className="sr-only">Traceability chat</h1>
        <p className="pt-eyebrow text-fg-muted">{range}</p>
        <button type="button" onClick={fresh} className="-my-3 min-h-12 px-2 type-body-sm font-medium text-accent-fg underline-offset-2 hover:underline">
          New chat
        </button>
      </div>
      <ol className="flex flex-col gap-8">
        {turns.map((t, i) => (
          <TurnView key={t.id} turn={t} latest={i === turns.length - 1} plant={plant} start={start} kind={kind} picks={picks} onAgain={() => again(t)} onChoose={choose} />
        ))}
      </ol>
      {!off && (
        <div className="chat-dock">
          <form onSubmit={send} className="chat-box">
            <input ref={box} aria-label="Your next question" placeholder="Ask the next question" maxLength={300} autoComplete="off" autoFocus className="chat-input" />
            <Send busy={busy} />
          </form>
        </div>
      )}
    </div>
  );
}

function Picks({ plant, questions }: { plant: string; questions: AskQuestion[] }) {
  return (
    <ul className="chat-picks">
      {questions.map((q) => {
        const Icon = ICONS[q];
        return (
          <li key={q}>
            <Link href={`/ask?plant=${plant}&q=${q}`} transitionTypes={["nav-forward"]} className="chat-pick">
              <Icon aria-hidden size={18} strokeWidth={2} className="text-accent-fg" />
              {QUESTIONS[q].pick}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}

type ViewProps = {
  turn: Turn;
  latest: boolean;
  plant: string;
  start: AskStart;
  kind: (q: AskQuestion) => string;
  picks: ReactNode;
  onAgain: () => void;
  onChoose: (text: string, asked: Asked) => void;
};

function TurnView({ turn, latest, plant, start, kind, picks, onAgain, onChoose }: ViewProps) {
  const { text, asked, state } = turn;
  const me = useRef<HTMLLIElement>(null);
  useEffect(() => {
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (latest) me.current?.scrollIntoView({ block: "start", behavior: still ? "auto" : "smooth" });
  }, [latest, state.is]);
  const busy = state.is === "reading" || state.is === "finding";
  const read = asked && QUESTIONS[asked.question].title;
  return (
    <li ref={me} className="chat-turn">
      <p className="chat-mine pt-rise">
        <span className="sr-only">You asked: </span>
        {text}
      </p>
      <div className="pt-rise flex flex-col gap-4">
        <div className="flex items-start gap-3.5">
          <Tracer size="small" busy={busy} />
          <p role="status" className="chat-says text-fg-primary">
            <Says turn={turn} />
          </p>
        </div>
        {busy && (
          <ul className="chat-card flex flex-col gap-4 px-8 py-6 type-body-sm">
            <Step done={state.is === "finding"}>{read ? `Read as: ${read}` : "Reading your question"}</Step>
            {state.is === "finding" && <Step>Searching {start.plant_name}’s records</Step>}
          </ul>
        )}
        {state.is === "done" && asked && <Answered answer={state.answer} asked={asked} plant={plant} kind={kind(asked.question)} start={start} />}
        {state.is === "need" && state.what === "days" && asked && latest && <Days asked={asked} plant={plant} start={start} onChoose={onChoose} />}
        {(state.is === "cant" || state.is === "off") && latest && <div className="sm:pl-[46px]">{picks}</div>}
        {state.is === "failed" && (
          <button type="button" onClick={onAgain} className={`${btn.ghost} ml-[46px] self-start`}>
            Try again
          </button>
        )}
        {state.is === "done" && asked && state.answer.status !== "answered" && <ReadAs asked={asked} plant={plant} kind={kind(asked.question)} start={start} />}
      </div>
    </li>
  );
}

function Says({ turn: { asked, state } }: { turn: Turn }) {
  if (state.is === "reading") return "Reading your question.";
  if (state.is === "finding") return asked?.value && asked.question !== "failures" ? `Looking up ${asked.value}.` : "Looking up failures.";
  if (state.is === "need") return state.what === "days" ? "For which days?" : asked ? QUESTIONS[asked.question].which : null;
  if (state.is === "cant") return "This chat can’t answer that yet. Here is what it can look up.";
  if (state.is === "off") return "Typing is off right now. You can still pick a question.";
  if (state.is === "failed") return "The search didn’t finish.";
  const { lead, rest } = state.answer;
  return (
    <>
      {whole(lead)} {rest && <span className="text-fg-muted">{whole(rest)}</span>}
    </>
  );
}

/** Short numbers such as T-42 stay on one line: a browser would break them at the hyphen. */
function whole(text: string): ReactNode[] {
  return text.split(/(\S*\d\S*)/).map((w, i) => (w.includes("-") && w.length < 20 ? <span key={i} className="whitespace-nowrap">{w}</span> : w));
}

function Step({ done = false, children }: { done?: boolean; children: ReactNode }) {
  return (
    <li className={`flex items-center gap-3.5 ${done ? "font-medium text-fg-primary" : "text-fg-secondary"}`}>
      {done ? (
        <Check aria-hidden size={18} strokeWidth={2.5} className="text-success-solid" />
      ) : (
        <span className="flex w-[18px] justify-center text-ai-solid">
          <Spin />
        </span>
      )}
      {children}
    </li>
  );
}

function Days({ asked, plant, start, onChoose }: { asked: Asked; plant: string; start: AskStart; onChoose: (text: string, asked: Asked) => void }) {
  const latest = start.examples.find((x) => x.question === "failures")?.value;
  return (
    <div className="flex flex-wrap gap-3 pl-[46px]">
      {latest && (
        <button type="button" className={btn.ghost} onClick={() => onChoose(dayMonth(latest), { ...asked, from: latest, to: latest })}>
          {dayMonth(latest)}, the latest
        </button>
      )}
      <button type="button" className={btn.ghost} onClick={() => onChoose("All days", { ...asked, from: "", to: "" })}>
        All days
      </button>
      <Link href={`/ask?plant=${plant}&q=failures`} transitionTypes={["nav-forward"]} className={btn.ghost}>
        Choose dates
      </Link>
    </div>
  );
}

function Answered({ answer, asked, plant, kind, start }: { answer: AskAnswer; asked: Asked; plant: string; kind: string; start: AskStart }) {
  // Tool changes and long part histories have no picture: their records are the answer.
  const drawn = Boolean(answer.group?.rows.length) || (asked.question === "history" && (answer.tables[0]?.rows.length ?? 0) <= 5);
  const [open, setOpen] = useState(!drawn);
  if (answer.status !== "answered") return null;
  const [table] = answer.tables;
  const what = asked.question === "failures" ? "failed checks" : table?.title.toLowerCase();
  const show = asked.question === "history" ? "records" : table?.total === 1 ? what?.replace(/s$/, "") : `${count(table?.total ?? 0)} ${what}`;
  return (
    <>
      <Picture answer={answer} kind={kind} />
      {answer.note && <p className="type-body-sm text-fg-secondary">{answer.note}</p>}
      <div className="flex flex-wrap items-center gap-x-4 gap-y-3">
        {table && drawn && (
          <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className={btn.ghost}>
            {open ? "Hide" : "Show"} the {open ? (asked.question === "history" ? "records" : what) : show}
          </button>
        )}
        <ReadAs asked={asked} plant={plant} kind={kind} start={start} />
      </div>
      {open && answer.tables.map((t) => <Records key={t.title} plant={plant} asked={asked} table={t} timeZone={answer.time_zone} />)}
    </>
  );
}

/** How the question was read, always in sight: a wrong reading must never pass as an answer. */
function ReadAs({ asked, plant, kind, start }: { asked: Asked; plant: string; kind: string; start: AskStart }) {
  const defect = asked.question === "failures" && asked.value ? (start.defects.find((d) => d.code === asked.value)?.name ?? asked.value) : "";
  const number = asked.question === "failures" ? defect : `${kind} ${asked.value}`;
  const q = query(plant, asked);
  const address = new URLSearchParams({ plant, q: asked.question, v: asked.value });
  for (const k of ["from", "to"]) if (q.get(k)) address.set(k, q.get(k)!);
  return (
    <p className="flex flex-wrap items-center gap-x-2.5 type-body-sm text-fg-muted">
      Read as <span className="font-medium text-fg-primary">{QUESTIONS[asked.question].title}</span>
      <span>{[number, days(asked)].filter(Boolean).join(", ")}</span>
      <Link href={`/ask?${address}`} transitionTypes={["nav-forward"]} className="-my-3.5 inline-flex min-h-12 items-center px-1 font-medium text-accent-fg underline-offset-2 hover:underline">
        Change
      </Link>
    </p>
  );
}

function days({ question, from, to }: Asked): string {
  if (from && to) return from === to ? dayMonth(from) : `${dayMonth(from)} to ${dayMonth(to)}`;
  if (from) return `since ${dayMonth(from)}`;
  if (to) return `up to ${dayMonth(to)}`;
  return question === "failures" ? "all days" : "";
}
