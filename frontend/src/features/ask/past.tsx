"use client";

import { Trash2 } from "lucide-react";
import { useEffect, useState } from "react";

import type { Talking } from "./talk";
import { btn, Problem, Spin } from "@/features/ncr/flow-ui";
import { apiDelete, apiGetClient } from "@/lib/api/client";
import type { AskChat } from "@/lib/api/types";
import { dayTime } from "@/lib/plant-time";

const FAILED = "That didn’t work. Try again.";

type Props = { plant: string; timeZone: string; talk: Pick<Talking, "id" | "reopen" | "dropped">; onDone: () => void };

/** The person's own chats in this plant, the last used first. Nobody else can open them. */
export function PastChats({ plant, timeZone, talk, onDone }: Props) {
  const [chats, setChats] = useState<AskChat[] | null>(null);
  const [busy, setBusy] = useState("");
  const [asking, setAsking] = useState(""); // the chat a "Delete?" is open on
  const [problem, setProblem] = useState<string | null>(null);

  useEffect(() => {
    let gone = false;
    apiGetClient<AskChat[]>(`/ask/chats?plant_id=${plant}`).then(
      (found) => !gone && setChats(found),
      () => !gone && setProblem("Your past chats didn’t load. Try again."),
    );
    return () => void (gone = true);
  }, [plant]);

  async function run(id: string, work: () => Promise<void>) {
    if (busy) return;
    setBusy(id);
    setProblem(null);
    try {
      await work();
    } catch {
      setProblem(FAILED);
    } finally {
      setBusy("");
    }
  }
  const open = (c: AskChat) =>
    run(c.id, async () => {
      await talk.reopen(c.id, c.updated_at);
      onDone();
    });
  const remove = (c: AskChat) =>
    run(c.id, async () => {
      await apiDelete(`/ask/chats/${c.id}`);
      talk.dropped(c.id);
      setChats((now) => now?.filter((x) => x.id !== c.id) ?? null);
    });

  return (
    <section aria-labelledby="past-chats" className="flex flex-col gap-4">
      <div className="flex items-center justify-between gap-4">
        <h2 id="past-chats" className="agent-says text-fg-primary">
          Past chats
        </h2>
        <button type="button" onClick={onDone} className="agent-link">
          Back
        </button>
      </div>
      {!chats && !problem && (
        <p role="status" className="flex items-center gap-3 type-body-sm text-fg-secondary">
          <Spin /> Loading your chats
        </p>
      )}
      {chats?.length === 0 && <p className="type-body-sm text-fg-secondary">No past chats yet. What you ask is kept here, only for you.</p>}
      {chats && chats.length > 0 && (
        <ul className="agent-card">
          {chats.map((c) => (
            <li key={c.id} className="flex min-h-16 items-center border-t border-subtle first:border-t-0">
              {asking === c.id ? (
                <div className="flex w-full flex-wrap items-center justify-between gap-3 px-5 py-2">
                  <p className="type-body-sm font-medium text-fg-primary">Delete this chat?</p>
                  <span className="flex gap-2">
                    <button type="button" autoFocus onClick={() => setAsking("")} className={btn.ghostSm}>
                      Keep
                    </button>
                    <button type="button" disabled={busy === c.id} onClick={() => void remove(c)} className={`${btn.ghostSm} text-danger-fg`}>
                      Delete
                    </button>
                  </span>
                </div>
              ) : (
                <>
                  <button type="button" onClick={() => void open(c)} className="agent-row min-w-0 flex-1 py-3 pr-2 pl-5">
                    <span className="block truncate type-body-sm font-medium text-fg-primary">{c.title}</span>
                    <span className="block type-caption text-fg-muted tnum">{busy === c.id ? "Opening" : dayTime(c.updated_at, timeZone)}</span>
                  </button>
                  <button type="button" aria-label={`Delete “${c.title}”`} onClick={() => setAsking(c.id)} className="agent-icon mr-2 text-fg-muted">
                    <Trash2 aria-hidden size={16} strokeWidth={2} />
                  </button>
                </>
              )}
            </li>
          ))}
        </ul>
      )}
      <Problem text={problem} />
    </section>
  );
}
