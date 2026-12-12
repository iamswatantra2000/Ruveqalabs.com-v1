"use client";

import { Check, LoaderCircle } from "lucide-react";
import { useState } from "react";

import { Arrow } from "./parts";

/** CTA buttons. Private preview: nothing is sent anywhere, so they show a calm note. */
export function BookActions() {
  const [note, setNote] = useState(false);
  return (
    <div className="flex w-full flex-col items-center gap-3">
      <div className="flex w-full flex-col gap-3 sm:w-auto sm:flex-row">
        <button type="button" onClick={() => setNote(true)} className="lp-btn lp-btn-primary rq-shine">
          Book a demo <Arrow />
        </button>
        <button type="button" onClick={() => setNote(true)} className="lp-btn lp-glass lp-btn-glass">
          Talk to us
        </button>
      </div>
      <p aria-live="polite" className="min-h-4 text-caption text-fg-muted">
        {note ? "Preview: booking opens at launch." : ""}
      </p>
    </div>
  );
}

type State = "idle" | "invalid" | "sending" | "done";

/** Newsletter field with real states (invalid, sending, done). No network in the preview. */
export function Newsletter() {
  const [state, setState] = useState<State>("idle");
  const [email, setEmail] = useState("");

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email.trim())) return setState("invalid");
    setState("sending");
    window.setTimeout(() => setState("done"), 700);
  };

  if (state === "done") {
    return (
      <p className="lp-glass flex h-[52px] items-center gap-2.5 rounded-full px-4 text-body text-fg-primary">
        <span className="grid size-5 place-items-center rounded-full bg-success-bg text-success-fg">
          <Check aria-hidden size={12} strokeWidth={3} />
        </span>
        You&apos;re on the list. One email a month.
      </p>
    );
  }

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-1.5">
      <div
        className={`lp-glass flex h-[52px] items-center gap-2 rounded-full py-1.5 pr-1.5 pl-4 ${state === "invalid" ? "border-danger-solid" : ""}`}
      >
        <label htmlFor="lp-news" className="sr-only">Work email</label>
        <input
          id="lp-news"
          type="email"
          value={email}
          onChange={(e) => {
            setEmail(e.target.value);
            if (state === "invalid") setState("idle");
          }}
          placeholder="you@yourplant.com"
          aria-invalid={state === "invalid"}
          aria-describedby="lp-news-msg"
          className="min-w-0 flex-1 bg-transparent text-body text-fg-primary outline-none placeholder:text-fg-muted"
        />
        <button
          type="submit"
          disabled={state === "sending"}
          className="inline-flex h-10 items-center gap-2 rounded-full bg-fg-primary px-4 text-body font-semibold text-canvas disabled:opacity-60"
        >
          {state === "sending" && <LoaderCircle aria-hidden size={14} className="animate-spin" />}
          Subscribe
        </button>
      </div>
      <p id="lp-news-msg" aria-live="polite" className="min-h-4 pl-4 text-caption text-danger-fg">
        {state === "invalid" ? "Enter a work email, like you@yourplant.com." : ""}
      </p>
    </form>
  );
}
