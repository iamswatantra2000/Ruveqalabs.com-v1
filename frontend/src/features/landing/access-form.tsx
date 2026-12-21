"use client";

import { Check, ChevronDown, ChevronRight, CircleCheck, Copy, LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";

const ROLES = [
  { value: "quality_engineer", label: "Quality engineer" },
  { value: "quality_head", label: "Quality head" },
  { value: "plant_head", label: "Plant head" },
  { value: "process_engineer", label: "Process engineer" },
  { value: "supplier_quality", label: "Supplier quality" },
  { value: "other", label: "Something else" },
] as const;

const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s.]{2,}$/;
const SITE_URL = "https://ruveqalabs.com";

type Ticket = { ticket: string; position: number; already_joined: boolean };

async function join(email: string, role: string): Promise<Ticket> {
  let resp: Response;
  try {
    resp = await fetch("/api/waitlist", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ email, role }),
    });
  } catch {
    throw new Error("We couldn't reach Ruveqalabs. Check your connection and try again.");
  }
  if (resp.ok) return (await resp.json()) as Ticket;
  if (resp.status === 422) throw new Error("That email doesn't look right. Go back and check it.");
  const body = (await resp.json().catch(() => null)) as { error?: { message?: string } } | null;
  throw new Error(body?.error?.message ?? "Something went wrong on our side. Try again in a minute.");
}

type State = { kind: "form"; error?: string; field?: "email"; sending?: boolean } | { kind: "joined"; ticket: Ticket };

/** Book a demo (Landing v3 CTA, Figma 135:885): work email + role in one form, one button.
 *  Same endpoint as before (/api/waitlist). States: idle, invalid email, sending, failed, joined,
 *  already joined. */
export function DemoForm() {
  const id = useId();
  const [email, setEmail] = useState("");
  const [role, setRole] = useState<string>(ROLES[0].value);
  const [state, setState] = useState<State>({ kind: "form" });
  const emailRef = useRef<HTMLInputElement>(null);
  const doneRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (state.kind === "joined") doneRef.current?.focus();
  }, [state.kind]);

  if (state.kind === "joined") {
    return (
      <div ref={doneRef} tabIndex={-1} className="outline-none focus-visible:shadow-none">
        <Joined email={email} ticket={state.ticket} />
      </div>
    );
  }

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const value = email.trim().toLowerCase();
    if (!EMAIL.test(value)) {
      setState({ kind: "form", field: "email", error: value ? "Enter an email like name@company.com." : "Enter your work email to book a demo." });
      emailRef.current?.focus();
      return;
    }
    setEmail(value);
    setState({ kind: "form", sending: true });
    try {
      setState({ kind: "joined", ticket: await join(value, role) });
    } catch (err) {
      setState({ kind: "form", error: (err as Error).message });
    }
  }

  const emailError = state.field === "email" ? state.error : undefined;
  return (
    <form noValidate onSubmit={submit} aria-label="Book a demo" aria-busy={state.sending ? true : undefined} className="flex flex-col gap-3">
      <label htmlFor={`${id}-email`} className="sr-only">Work email</label>
      <input
        ref={emailRef}
        id={`${id}-email`}
        type="email"
        inputMode="email"
        autoComplete="email"
        placeholder="you@yourplant.com"
        value={email}
        aria-invalid={emailError ? true : undefined}
        aria-describedby={emailError ? `${id}-error` : undefined}
        onChange={(e) => {
          setEmail(e.target.value);
          if (state.error) setState({ kind: "form" });
        }}
        className="lp-input h-[52px] w-full rounded-[12px] px-4 text-[16px] text-fg-primary outline-none placeholder:text-fg-muted aria-invalid:border-danger-solid"
      />
      {emailError && (
        <p id={`${id}-error`} className="flex items-center gap-1.5 text-[13px] text-danger-fg">
          <TriangleAlert aria-hidden size={14} strokeWidth={1.5} className="shrink-0" />
          {emailError}
        </p>
      )}
      <label htmlFor={`${id}-role`} className="sr-only">Your role</label>
      <div className="relative">
        <select
          id={`${id}-role`}
          value={role}
          onChange={(e) => setRole(e.target.value)}
          className="lp-input h-[52px] w-full appearance-none rounded-[12px] pr-10 pl-4 text-[14px] text-fg-primary outline-none sm:text-[15px]"
        >
          {ROLES.map((r) => (
            <option key={r.value} value={r.value}>
              Role · {r.label}
            </option>
          ))}
        </select>
        <ChevronDown aria-hidden size={16} className="pointer-events-none absolute top-1/2 right-4 -translate-y-1/2 text-fg-muted" />
      </div>
      {state.error && !emailError && <Alert>{state.error}</Alert>}
      <button type="submit" disabled={state.sending} data-magnetic className="lp-btn lp-btn-primary rq-shine mt-1 w-full disabled:cursor-progress disabled:opacity-70">
        {state.sending ? <LoaderCircle aria-hidden size={16} className="animate-spin" /> : null}
        Book my demo
        {!state.sending && <ChevronRight aria-hidden size={16} strokeWidth={2} className="lp-arrow" />}
      </button>
    </form>
  );
}

function Alert({ children }: { children: React.ReactNode }) {
  return (
    <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 text-left type-body-sm text-danger-fg">
      <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
      {children}
    </p>
  );
}

function Joined({ email, ticket }: { email: string; ticket: Ticket }) {
  const [copied, setCopied] = useState(false);
  const again = ticket.already_joined;

  async function copy() {
    try {
      await window.navigator.clipboard.writeText(SITE_URL);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2400);
    } catch {
      setCopied(false);
    }
  }

  return (
    <div role="status" className="flex flex-col gap-4">
      <div className="flex items-center gap-2 type-body font-semibold text-fg-primary">
        <CircleCheck aria-hidden size={20} strokeWidth={1.5} className="text-success-fg" />
        {again ? "You've already asked for access" : "Request received"}
      </div>
      <div className="flex w-full items-center justify-between gap-4 rounded-card border border-default bg-sunken px-5 py-4 text-left">
        <div className="flex flex-col gap-1.5">
          <span className="type-label text-fg-muted">Place in line</span>
          <span className="type-signal-numeral text-fg-primary">{ticket.position.toLocaleString("en-US")}</span>
        </div>
        <div className="flex flex-col items-end gap-1.5 text-right">
          <span className="type-id text-fg-secondary">{ticket.ticket}</span>
          <span className="max-w-[200px] truncate type-caption text-fg-muted">{email}</span>
        </div>
      </div>
      <p className="type-body-sm text-fg-secondary">
        {again ? "That email asked earlier, so it keeps its place." : "We'll email you to set up a demo on your own data."}
      </p>
      <button
        type="button"
        onClick={copy}
        className="inline-flex h-control-md w-fit items-center gap-2 rounded-button border border-strong bg-raised px-3.5 type-body-sm font-semibold whitespace-nowrap text-fg-primary duration-fast hover:bg-sunken"
      >
        {copied ? <Check aria-hidden size={16} strokeWidth={1.5} /> : <Copy aria-hidden size={16} strokeWidth={1.5} />}
        {copied ? "Link copied" : "Copy the link for a colleague"}
      </button>
      <span aria-live="polite" className="sr-only">
        {copied ? "Link copied" : ""}
      </span>
    </div>
  );
}
