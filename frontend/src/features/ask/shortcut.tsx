"use client";

import { ArrowUp } from "lucide-react";
import { useRouter } from "next/navigation";
import { type FormEvent, useRef, useSyncExternalStore } from "react";

/** The question typed in the shortcut, until the chat opens and asks it. Kept out of the address:
 *  addresses end up in logs. */
let waiting: string | undefined;

export function takeWaiting(): string | undefined {
  const text = waiting;
  waiting = undefined;
  return text;
}

const never = () => () => {};

/** The round send button. Off until the page can act on it: an Enter before that would reload the
 *  page and lose the question. */
export function Send({ busy = false }: { busy?: boolean }) {
  const ready = useSyncExternalStore(never, () => true, () => false);
  return (
    <button type="submit" aria-label="Ask" disabled={busy || !ready} className="chat-send">
      <ArrowUp aria-hidden size={20} strokeWidth={2.25} />
    </button>
  );
}

/** The chat's question box on another page. An empty box just opens the chat. */
export function AskShortcut() {
  const router = useRouter();
  const box = useRef<HTMLInputElement>(null);
  function open(e: FormEvent) {
    e.preventDefault();
    waiting = box.current?.value.trim() || undefined;
    router.push("/ask", { transitionTypes: ["nav-forward"] });
  }
  return (
    <form onSubmit={open} aria-label="Ask about your plant’s records" className="chat-box pt-rise pt-rise-2">
      <input ref={box} aria-label="Your question" placeholder="Ask about a lot, a part, a tool or a dispatch note" maxLength={300} autoComplete="off" className="chat-input" />
      <Send />
    </form>
  );
}
