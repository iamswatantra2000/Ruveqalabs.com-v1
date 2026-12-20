"use client";

import { useMemo, useSyncExternalStore } from "react";

import type { Asked } from "./questions";
import { apiGetClient, apiPost } from "@/lib/api/client";
import { ApiError, type AskAnswer, type AskNext, type AskQuestion, type AskRead, type AskTalk, type AskTold, type AskTurn } from "@/lib/api/types";

export type State =
  | { is: "reading" }
  | { is: "finding" }
  | { is: "done"; answer: AskAnswer }
  | { is: "told"; told: AskTold }
  | { is: "need"; what: "value" | "days" }
  | { is: "cant"; next: AskNext[] }
  | { is: "talk"; kind: AskTalk; say: string[] }
  | { is: "off" }
  | { is: "failed" };
/** One thing typed or picked, and what came of it. `asked`: how it was read. `id` is its place in
 *  the chat, from 1: the backend keeps it under that number. `about`: a question about quality in
 *  full, when it isn't one of the six. */
export type Turn = { id: number; text: string; asked?: Asked; about?: string; state: State };

const HALF_DAY = 12 * 3600_000;

/** `since`: reopened from the past chats, last used then, and not just now. `off`: AI turned out to be off. */
type Talk = { key: string; id: string; turns: Turn[]; off: boolean; since?: string };

/** The conversation on screen. It lives outside the pages, so the corner panel and the
 *  Traceability screen show the same one and it survives moving between pages. The backend keeps
 *  every question for the person who asked; nothing is stored in the browser, because a plant
 *  computer is shared. */
const NONE: Talk = { key: "", id: "", turns: [], off: false };
let talk = NONE;
const listeners = new Set<() => void>();

function put(next: Talk) {
  talk = next;
  listeners.forEach((f) => f());
}
function listen(f: () => void) {
  listeners.add(f);
  return () => void listeners.delete(f);
}

/** After these, what can be asked is offered again; after thanks or goodbye it is not. */
export const offers = ({ state: s }: Turn) => s.is === "talk" && (s.kind === "hello" || s.kind === "how" || s.kind === "about");

export const working = (turns: Turn[]) => turns.some((t) => t.state.is === "reading" || t.state.is === "finding");
const days = (a: Asked) => ({ ...a, from: a.from || null, to: a.to || null });
const fromNext = (n: AskNext, question: AskQuestion): Asked => ({ question, value: n.value, from: n.from ?? "", to: n.to ?? "" });

function change(id: number, next: Partial<Turn>) {
  put({ ...talk, turns: talk.turns.map((t) => (t.id === id ? { ...t, ...next } : t)) });
}

async function find(plant: string, id: number, asked: Asked, text: string, latest = false) {
  const chat = talk.id; // an answer to a chat that is no longer open is dropped
  change(id, { text, asked, about: undefined, state: { is: "finding" } });
  let state: State;
  try {
    state = { is: "done", answer: await apiPost<AskAnswer>("/ask/answer", { plant_id: plant, text, latest, chat: { id: chat, n: id }, ...days(asked) }) };
  } catch {
    state = { is: "failed" };
  }
  if (chat !== talk.id) return;
  change(id, { state, ...(state.is === "done" && { asked: { ...asked, value: state.answer.value } }) });
}

/** A question about quality: answered from the plant's NCRs, 8Ds and actions, and the guides. */
async function tell(plant: string, id: number, about: string, text: string) {
  const chat = talk.id;
  change(id, { text, about, asked: undefined, state: { is: "finding" } });
  let state: State;
  let off = false;
  try {
    state = { is: "told", told: await apiPost<AskTold>("/ask/tell", { plant_id: plant, text, about, chat: { id: chat, n: id } }) };
  } catch (err) {
    off = noAi(err);
    state = { is: off ? "off" : "failed" };
  }
  if (chat !== talk.id) return;
  if (off) put({ ...talk, off });
  change(id, { state });
}
const noAi = (err: unknown) => err instanceof ApiError && (err.code === "ai_unavailable" || err.code === "ai_cap_reached");

/** What a new question can follow on from: "who owns it?" needs the answer before it too. */
function before(id: number) {
  const t = talk.turns.filter((t) => t.id < id && (t.asked || t.about)).at(-1);
  if (t?.asked) return days(t.asked);
  if (!t?.about) return undefined;
  const said = t.state.is === "told" ? t.state.told.lines.map((l) => l.text).join(" ") : "";
  return { question: "quality", value: t.about, said: said.slice(0, 1500) };
}

async function read(plant: string, id: number, text: string) {
  const chat = talk.id;
  change(id, { asked: undefined, about: undefined, state: { is: "reading" } });
  try {
    const r = await apiPost<AskRead>("/ask/read", { plant_id: plant, text, last: before(id), chat: { id: chat, n: id } });
    if (chat !== talk.id) return;
    const { asked, about, state } = readState(r);
    if (about) await tell(plant, id, about, text);
    else if (state) change(id, { asked, state });
    else if (asked) await find(plant, id, asked, text, r.latest);
  } catch (err) {
    if (chat !== talk.id) return;
    const off = noAi(err);
    if (off) put({ ...talk, off });
    change(id, { state: { is: off ? "off" : "failed" } });
  }
}

function readState(r: AskRead): { asked?: Asked; about?: string; state?: State } {
  if (r.question === "quality") return { about: r.value };
  if (r.talk) return { state: { is: "talk", kind: r.talk, say: r.say ?? [] } };
  if (!r.question) return { state: { is: "cant", next: r.next ?? [] } };
  const asked = { question: r.question, value: r.value, from: r.from ?? "", to: r.to ?? "" };
  return { asked, ...(r.need && { state: { is: "need", what: r.need } as const }) };
}

/** A kept question as it was shown then: the answer is not looked up again. */
function kept(t: AskTurn): Turn {
  const { asked, about, state } = t.read ? readState(t.read) : {};
  const given: State | null = t.answer && ("lines" in t.answer ? { is: "told", told: t.answer } : { is: "done", answer: t.answer });
  return { id: t.n, text: t.text, asked, about, state: given ?? state ?? { is: "failed" } };
}

export type Talking = ReturnType<typeof useTalk>;

export function useTalk(plant: string, person: string) {
  const key = `${person} ${plant}`;
  const now = useSyncExternalStore(listen, () => (talk.key === key ? talk : NONE), () => NONE);
  const doing = useMemo(() => {
    const mine = () => {
      if (talk.key !== key || !talk.id) put({ key, id: crypto.randomUUID(), turns: [], off: talk.key === key && talk.off });
    };
    const add = (text: string) => {
      mine();
      const id = (talk.turns.at(-1)?.id ?? 0) + 1;
      put({ ...talk, turns: [...talk.turns, { id, text, state: { is: "reading" } }] });
      return id;
    };
    const free = () => talk.key !== key || !working(talk.turns);
    return {
      /** Something typed: AI reads which question it is. */
      ask(text: string) {
        if (free()) void read(plant, add(text), text);
      },
      /** A question that was picked: looked up as it is. */
      choose(text: string, asked: Asked) {
        if (free()) void find(plant, add(text), asked, text);
      },
      /** A question that was offered. */
      pick(n: AskNext) {
        if (!free()) return;
        if (n.question === "quality") void tell(plant, add(n.text), n.value, n.text);
        else void find(plant, add(n.text), fromNext(n, n.question), n.text);
      },
      /** The same turn with another number or question. */
      change(id: number, text: string, asked: Asked) {
        if (free()) void find(plant, id, asked, text);
      },
      again(t: Turn) {
        if (free()) void (t.asked ? find(plant, t.id, t.asked, t.text) : t.about ? tell(plant, t.id, t.about, t.text) : read(plant, t.id, t.text));
      },
      fresh: () => put({ ...NONE, key, off: talk.key === key && talk.off }),
      async reopen(id: string, since: string) {
        const turns = await apiGetClient<AskTurn[]>(`/ask/chats/${id}`);
        put({ key, id, turns: turns.map(kept), off: talk.key === key && talk.off, since: Date.now() - Date.parse(since) > HALF_DAY ? since : undefined });
      },
      /** The chat on screen was deleted: start clean. */
      dropped(id: string) {
        if (talk.id === id) put({ ...NONE, key, off: talk.off });
      },
    };
  }, [key, plant]);
  return { ...now, ...doing, busy: working(now.turns) };
}
