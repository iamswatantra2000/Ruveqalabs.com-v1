"use client";

import { ChevronRight, CircleAlert, Clock, History, Layers, Maximize2, Package, Plus, Repeat, Route, Truck, Wrench, X, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { type FormEvent, type KeyboardEvent, useEffect, useId, useRef, useState, useSyncExternalStore } from "react";

import { PastChats } from "./past";
import { OPEN, Reply, Six, starters } from "./reply";
import { Send } from "./send";
import { type Talking, useTalk } from "./talk";
import { Tracer } from "./tracer";
import { btn } from "@/features/ncr/flow-ui";
import { apiGetClient } from "@/lib/api/client";
import type { AskQuestion, AskStart, AskSuggestion } from "@/lib/api/types";
import { day } from "@/lib/plant-time";

export const ICONS: Record<AskQuestion, LucideIcon> = { lot_used: Layers, history: Package, tool_parts: Wrench, tool_changes: Repeat, failures: CircleAlert, dispatch: Truck };
const KINDS: Record<string, LucideIcon> = { "Material lot": Layers, "Dispatch note": Truck, Tool: Wrench, Station: Route, "Part or lot": Package };

type Plant = { id: string; name: string };

/** The pages it sits on: where people work on an NCR. Not the Traceability screen (the same chat),
 *  nor the Quality Intelligence page, whose Traceability card opens it. */
const PAGES = /^\/(home|ncrs)(\/|$)/;

/* Open or closed, and which plant: kept while moving between pages, forgotten on a reload. */
let shown: { open: boolean; plant: string } = { open: false, plant: "" };
const listeners = new Set<() => void>();
function show(next: Partial<typeof shown>) {
  shown = { ...shown, ...next };
  listeners.forEach((f) => f());
}
const listen = (f: () => void) => {
  listeners.add(f);
  return () => void listeners.delete(f);
};
const CLOSED = shown;

/** The Quality agent: a button in the corner, and a chat that floats over the work without hiding
 *  or dimming it (Figma "Quality Intelligence · AI agent"). */
export function QualityAgent({ plants, person }: { plants: Plant[]; person: string }) {
  const path = usePathname();
  const { open, plant: picked } = useSyncExternalStore(listen, () => shown, () => CLOSED);
  const button = useRef<HTMLButtonElement>(null);
  const was = useRef(open);
  useEffect(() => {
    if (was.current && !open) button.current?.focus({ preventScroll: true });
    was.current = open;
  }, [open]);

  if (!plants.length || !PAGES.test(path)) return null;
  const plant = plants.find((p) => p.id === picked) ?? (plants.length === 1 ? plants[0] : undefined);
  return (
    <div className="agent">
      {open ? (
        <section
          role="dialog"
          aria-label="Quality agent"
          className="agent-panel"
          onKeyDown={(e) => {
            if (e.key === "Escape") show({ open: false });
          }}
        >
          {plant ? (
            <Panel key={plant.id} plant={plant} person={person} many={plants.length > 1} />
          ) : (
            <>
              <Head />
              <div className="agent-talk flex flex-col justify-end gap-4">
                <h2 className="agent-ask text-fg-primary">Which plant?</h2>
                <ul className="flex flex-col gap-2.5 pb-6">
                  {plants.map((p, i) => (
                    <li key={p.id}>
                      <button type="button" autoFocus={i === 0} onClick={() => show({ plant: p.id })} className="agent-start">
                        <span className="min-w-0 flex-1 type-body font-medium text-fg-primary">{p.name}</span>
                        <ChevronRight aria-hidden size={16} strokeWidth={2} className="text-fg-muted" />
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            </>
          )}
        </section>
      ) : (
        <button ref={button} type="button" aria-haspopup="dialog" onClick={() => show({ open: true })} className="agent-button">
          <Tracer size="small" px={36} />
          Quality agent
        </button>
      )}
    </div>
  );
}

function Head({ children }: { children?: React.ReactNode }) {
  return (
    <header className="agent-head">
      <Tracer size="small" px={28} />
      <p className="flex-1 type-body font-semibold text-fg-primary">Quality agent</p>
      {children}
      <button type="button" aria-label="Close" onClick={() => show({ open: false })} className="agent-icon">
        <X aria-hidden size={18} strokeWidth={2} />
      </button>
    </header>
  );
}

function Panel({ plant, person, many }: { plant: Plant; person: string; many: boolean }) {
  const talk = useTalk(plant.id, person);
  const [start, setStart] = useState<AskStart | "failed" | null>(null);
  const [tries, setTries] = useState(0);
  const [past, setPast] = useState(false);
  useEffect(() => {
    let gone = false;
    apiGetClient<AskStart>(`/ask?plant_id=${plant.id}`).then(
      (s) => !gone && setStart(s),
      () => !gone && setStart("failed"),
    );
    return () => void (gone = true);
  }, [plant.id, tries]);

  const ready = start !== null && start !== "failed" ? start : null;
  const off = talk.off || ready?.typing === false;
  return (
    <>
      <Head>
        <button type="button" aria-label="Past chats" aria-pressed={past} title="Past chats" onClick={() => setPast(!past)} className="agent-icon">
          <History aria-hidden size={18} strokeWidth={2} />
        </button>
        {talk.turns.length > 0 && (
          <button
            type="button"
            aria-label="New chat"
            title="New chat"
            onClick={() => {
              talk.fresh();
              setPast(false);
            }}
            className="agent-icon"
          >
            <Plus aria-hidden size={18} strokeWidth={2} />
          </button>
        )}
        <Link href={`/ask?plant=${plant.id}`} aria-label="Open on the full screen" title="Full screen" transitionTypes={["nav-forward"]} className="agent-icon">
          <Maximize2 aria-hidden size={16} strokeWidth={2} />
        </Link>
      </Head>
      <div className="agent-talk">
        {start === "failed" ? (
          <div className="flex flex-col gap-4 pt-6">
            <p role="alert" className="agent-says text-fg-primary">
              The plant’s records didn’t load.
            </p>
            <button
              type="button"
              onClick={() => {
                setStart(null);
                setTries(tries + 1);
              }}
              className={`${btn.ghost} self-start`}
            >
              Try again
            </button>
          </div>
        ) : !ready ? null : past ? (
          <PastChats plant={plant.id} timeZone={ready.time_zone} talk={talk} onDone={() => setPast(false)} />
        ) : talk.turns.length ? (
          <>
            {talk.since && <p className="pb-4 text-center type-caption text-fg-muted">From {day(talk.since, ready.time_zone)}. Ask again for today’s records.</p>}
            <ol className="flex flex-col gap-8">
              {talk.turns.map((t, i) => (
                <Reply key={`${talk.id} ${t.id}`} turn={t} latest={i === talk.turns.length - 1} plant={plant.id} start={ready} talk={talk} />
              ))}
            </ol>
          </>
        ) : (
          <First start={ready} talk={talk} off={off} plant={many ? plant.name : ""} />
        )}
      </div>
      {ready && !off && !past && <Box plant={plant.id} talk={talk} />}
    </>
  );
}

function First({ start, talk, off, plant }: { start: AskStart; talk: Talking; off: boolean; plant: string }) {
  const none = !start.examples.length;
  return (
    <div className="flex min-h-full flex-col justify-end gap-6 pb-4">
      <div className="pt-rise">
        <Tracer size="large" />
      </div>
      <div className="flex flex-col gap-1">
        <h2 className="agent-ask text-fg-primary">{off && none ? "This plant has no records yet." : "What do you want to know?"}</h2>
        {off && !none && <p className="type-body-sm text-fg-secondary">Typing is off right now. You can still pick a question.</p>}
        {plant && (
          <p className="flex items-center gap-2 type-body-sm text-fg-secondary">
            {plant}
            <button type="button" onClick={() => show({ plant: "" })} className="agent-link">
              Change
            </button>
          </p>
        )}
      </div>
      {off ? (
        <Six start={start} talk={talk} open />
      ) : (
        <ul className="flex flex-col gap-2.5">
          <li>
            <button type="button" onClick={() => talk.pick({ text: OPEN, question: "quality", value: OPEN, from: null, to: null })} className="agent-start">
              <Clock aria-hidden size={20} strokeWidth={1.75} className="shrink-0 text-accent-fg" />
              <span className="min-w-0 flex-1">
                <span className="block type-body font-medium text-fg-primary">{OPEN}</span>
                <span className="block truncate type-body-sm text-fg-secondary">8Ds and actions</span>
              </span>
              <ChevronRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-fg-muted" />
            </button>
          </li>
          {starters(start).map((s) => {
            const Icon = ICONS[s.question];
            return (
              <li key={s.question}>
                <button type="button" onClick={() => talk.choose(s.text, s.asked)} className="agent-start">
                  <Icon aria-hidden size={20} strokeWidth={1.75} className="shrink-0 text-accent-fg" />
                  <span className="min-w-0 flex-1">
                    <span className="block type-body font-medium text-fg-primary">{s.title}</span>
                    <span className="block truncate type-body-sm text-fg-secondary">{s.detail}</span>
                  </span>
                  <ChevronRight aria-hidden size={16} strokeWidth={2} className="shrink-0 text-fg-muted" />
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

/** The number being typed at the end of the sentence: "where did 88". */
const tail = (text: string) => /(\S*\d\S*)$/.exec(text)?.[1] ?? "";
const bare = (s: string) => s.replace(/[^a-z0-9]/gi, "").toUpperCase();

/** The question box. Part of a number offers the plant's real ones; Enter always sends what is
 *  typed, unless one was chosen with the arrow keys. */
function Box({ plant, talk }: { plant: string; talk: Talking }) {
  const id = useId();
  const box = useRef<HTMLInputElement>(null);
  const [text, setText] = useState("");
  const [found, setFound] = useState<{ typed: string; list: AskSuggestion[] }>({ typed: "", list: [] });
  const [at, setAt] = useState(-1);
  const typed = tail(text);
  const list = typed && found.typed === typed && !found.list.some((x) => bare(x.value) === bare(typed)) ? found.list : [];

  useEffect(() => {
    if (bare(typed).length < 2) return;
    let gone = false;
    const soon = setTimeout(() => {
      apiGetClient<AskSuggestion[]>(`/ask/suggest?${new URLSearchParams({ plant_id: plant, text: typed.slice(0, 80) })}`).then(
        (x) => !gone && setFound({ typed, list: x }),
        () => {}, // only a help: without it the question can still be sent
      );
    }, 150);
    return () => {
      gone = true;
      clearTimeout(soon);
    };
  }, [plant, typed]);

  function write(next: string) {
    setText(next);
    setAt(-1);
  }
  function take(x: AskSuggestion) {
    write(`${text.slice(0, text.length - typed.length)}${x.value} `);
    box.current?.focus();
  }
  function send(e: FormEvent) {
    e.preventDefault();
    if (list[at]) return take(list[at]);
    if (!text.trim() || talk.busy) return;
    talk.ask(text.trim());
    write("");
  }
  function key(e: KeyboardEvent) {
    if (!list.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const step = e.key === "ArrowDown" ? 1 : -1;
      setAt((now) => (now + step + 1 + list.length + 1) % (list.length + 1) - 1);
    } else if (e.key === "Escape") {
      e.stopPropagation();
      setFound({ typed: "", list: [] });
    }
  }
  return (
    <div className="agent-dock">
      {list.length > 0 && (
        <ul id={id} role="listbox" aria-label="Numbers in this plant" className="agent-offer">
          {list.map((x, i) => {
            const Icon = KINDS[x.label] ?? Package;
            return (
              <li key={`${x.label} ${x.value}`} id={`${id}-${i}`} role="option" aria-selected={i === at} onPointerDown={(e) => e.preventDefault()} onClick={() => take(x)}>
                <Icon aria-hidden size={18} strokeWidth={1.75} className="shrink-0" />
                <span className="min-w-0 truncate font-mono text-[13.5px] font-medium text-fg-primary">{x.value}</span>
                <span className="shrink-0 type-body-sm text-fg-secondary">{x.label}</span>
              </li>
            );
          })}
        </ul>
      )}
      <form onSubmit={send} className="agent-box">
        <input
          ref={box}
          role="combobox"
          aria-expanded={list.length > 0}
          aria-controls={id}
          aria-autocomplete="list"
          aria-activedescendant={at >= 0 ? `${id}-${at}` : undefined}
          aria-label="Your question"
          placeholder="Ask anything about quality"
          value={text}
          onChange={(e) => write(e.target.value)}
          onKeyDown={key}
          maxLength={300}
          autoComplete="off"
          autoFocus
          className="chat-input"
        />
        <Send busy={talk.busy || !text.trim()} />
      </form>
    </div>
  );
}
