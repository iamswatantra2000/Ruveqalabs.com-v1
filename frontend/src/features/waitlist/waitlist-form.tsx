"use client";

import { Check, ChevronLeft, CircleCheck, Copy, LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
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
type Step =
  | { kind: "email"; error?: string }
  | { kind: "role"; sending?: string; error?: string }
  | { kind: "joined"; ticket: Ticket };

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

/** The one action on ruveqalabs.com, in two short steps: email, then role (one tap sends it).
 *  States: email, invalid email, role, sending, failed, joined, already joined. */
export function WaitlistForm() {
  const id = useId();
  const [email, setEmail] = useState("");
  const [step, setStep] = useState<Step>({ kind: "email" });
  const emailRef = useRef<HTMLInputElement>(null);
  const stepRef = useRef<HTMLDivElement>(null);

  // Move focus with the step, so keyboard and screen-reader users follow along.
  useEffect(() => {
    if (step.kind === "role" && !step.sending && !step.error) stepRef.current?.querySelector<HTMLButtonElement>("button[data-role]")?.focus();
    if (step.kind === "joined") stepRef.current?.focus();
  }, [step]);

  if (step.kind === "joined") {
    return (
      <div ref={stepRef} tabIndex={-1} className="rq-step outline-none focus-visible:shadow-none">
        <Joined email={email} ticket={step.ticket} />
      </div>
    );
  }

  if (step.kind === "role") {
    const sending = step.sending;
    async function pick(role: string) {
      setStep({ kind: "role", sending: role });
      try {
        setStep({ kind: "joined", ticket: await join(email, role) });
      } catch (err) {
        setStep({ kind: "role", error: (err as Error).message });
      }
    }
    return (
      <div ref={stepRef} className="rq-step flex flex-col items-center gap-4">
        <p id={`${id}-role-q`} className="type-body text-fg-secondary">
          Last step. Which is closest to your role?
        </p>
        <div role="group" aria-labelledby={`${id}-role-q`} aria-busy={sending ? true : undefined} className="grid w-full grid-cols-2 gap-2 sm:grid-cols-3">
          {ROLES.map((r) => (
            <button
              key={r.value}
              type="button"
              data-role={r.value}
              disabled={Boolean(sending)}
              onClick={() => pick(r.value)}
              className="flex h-control-lg items-center justify-center gap-2 rounded-button border border-default bg-surface px-3 type-body-sm font-medium whitespace-nowrap text-fg-primary duration-fast hover:border-accent-fg hover:bg-accent-subtle disabled:cursor-progress disabled:opacity-45 data-[on=true]:border-accent-fg data-[on=true]:bg-accent-subtle data-[on=true]:opacity-100"
              data-on={sending === r.value}
            >
              {sending === r.value && <LoaderCircle aria-hidden size={14} strokeWidth={1.5} className="animate-spin" />}
              {r.label}
            </button>
          ))}
        </div>
        {step.error && <Alert>{step.error}</Alert>}
        <button
          type="button"
          disabled={Boolean(sending)}
          onClick={() => {
            setStep({ kind: "email" });
            window.requestAnimationFrame(() => emailRef.current?.focus());
          }}
          className="inline-flex h-control-sm items-center gap-1 rounded-button px-2 type-caption text-fg-muted duration-fast hover:text-fg-primary disabled:opacity-45"
        >
          <ChevronLeft aria-hidden size={14} strokeWidth={1.5} />
          {email}
        </button>
      </div>
    );
  }

  function next(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const value = email.trim().toLowerCase();
    if (!EMAIL.test(value)) {
      setStep({ kind: "email", error: value ? "Enter an email like name@company.com." : "Enter your work email to join." });
      emailRef.current?.focus();
      return;
    }
    setEmail(value);
    setStep({ kind: "role" });
  }

  const error = step.error;
  return (
    <form noValidate onSubmit={next} aria-label="Join the waitlist" className="rq-step flex flex-col items-center gap-3">
      <label htmlFor={`${id}-email`} className="sr-only">
        Work email
      </label>
      <div
        className={`flex h-14 w-full items-center gap-2 rounded-card border bg-surface p-1.5 pl-4 duration-fast focus-within:border-accent-fg focus-within:shadow-focus ${error ? "border-danger-solid" : "border-control hover:border-strong"}`}
      >
        <input
          ref={emailRef}
          id={`${id}-email`}
          type="email"
          inputMode="email"
          autoComplete="email"
          placeholder="Work email"
          value={email}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? `${id}-error` : `${id}-note`}
          onChange={(e) => {
            setEmail(e.target.value);
            if (error) setStep({ kind: "email" });
          }}
          className="h-full min-w-0 flex-1 bg-transparent type-body text-[16px] text-fg-primary outline-none placeholder:text-fg-muted focus-visible:shadow-none"
        />
        <button
          type="submit"
          data-magnetic
          className="h-full shrink-0 rounded-button bg-accent-bg px-4 type-body font-semibold whitespace-nowrap text-fg-on-accent duration-fast hover:bg-accent-hover"
        >
          Join the waitlist
        </button>
      </div>
      {error ? (
        <p id={`${id}-error`} className="flex items-center gap-1.5 type-caption text-danger-fg">
          <TriangleAlert aria-hidden size={14} strokeWidth={1.5} className="shrink-0" />
          {error}
        </p>
      ) : (
        <p id={`${id}-note`} className="type-caption text-fg-muted">
          One email when your plant can start. Nothing else.
        </p>
      )}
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

  useEffect(() => {
    window.dispatchEvent(new Event("rq:joined")); // the page flares the evidence line
  }, []);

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
    <div role="status" className="flex flex-col items-center gap-5">
      <div className="flex items-center gap-2 type-body font-semibold text-fg-primary">
        <CircleCheck aria-hidden size={20} strokeWidth={1.5} className="text-success-fg" />
        {again ? "You're already on the list" : "You're on the list"}
      </div>
      <div className="flex w-full items-center justify-between gap-4 rounded-card border border-default bg-surface px-5 py-4 text-left">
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
        {again ? "That email joined earlier, so it keeps its first place." : "We'll email you when your plant can start."}
      </p>
      <button
        type="button"
        onClick={copy}
        className="inline-flex h-control-md items-center gap-2 rounded-button border border-strong bg-raised px-3.5 type-body-sm font-semibold whitespace-nowrap text-fg-primary duration-fast hover:bg-sunken"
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
