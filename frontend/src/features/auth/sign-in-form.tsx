"use client";

import { ArrowRight, LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
import { useRouter } from "next/navigation";
import { useId, useRef, useState } from "react";

import { apiPost } from "@/lib/api/client";
import { ApiError, type Me } from "@/lib/api/types";

const LENGTH = 12;

/** Keep letters and digits, upper-case them and group them 4-4-4 as the person types, the way
 *  the ID is printed on their slip. The server also forgives O/I/L for 0/1. */
function shape(raw: string): string {
  const chars = raw.toUpperCase().replace(/[^0-9A-Z]/g, "").slice(0, LENGTH);
  return chars.replace(/(.{4})(?=.)/g, "$1-");
}
const count = (v: string) => v.replace(/-/g, "").length;

type Problem = { message: string; field: boolean; blocked?: boolean };

/** Sign in with the Ruveqalabs Employee ID alone: no registration, no password (ADR-012).
 *  States: default, incomplete, wrong ID (one message, never more), too many tries, access
 *  paused, no plant, offline, sending. */
/** The gateway answered but the API didn't (a dropped connection, a restart): safe to try again,
 *  because a sign-in that never reached the API changed nothing. */
const BLIP = new Set([0, 502, 503, 504]);
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** Sign in, riding out short gaps: up to 2 more tries, 1.5 s then 3 s apart (about 5 s in all). */
async function signIn(employeeId: string): Promise<Me> {
  for (const wait of [1500, 3000, 0]) {
    try {
      return await apiPost<Me>("/auth/sign-in", { employee_id: employeeId });
    } catch (err) {
      if (!(err instanceof ApiError) || !BLIP.has(err.status) || wait === 0) throw err;
      await sleep(wait);
    }
  }
  throw new ApiError(0, "offline", "");
}

export function SignInForm({ next }: { next: string }) {
  const id = useId();
  const router = useRouter();
  const [value, setValue] = useState("");
  const [sending, setSending] = useState(false);
  const [problem, setProblem] = useState<Problem | null>(null);
  const input = useRef<HTMLInputElement>(null);

  function fail(p: Problem) {
    setProblem(p);
    input.current?.focus();
  }

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (count(value) === 0) return fail({ field: true, message: "Enter your Employee ID." });
    if (count(value) < LENGTH)
      return fail({ field: true, message: `That's ${count(value)} of ${LENGTH} characters. Check your ID slip.` });

    setSending(true);
    setProblem(null);
    try {
      await signIn(value);
      router.replace(next);
      router.refresh();
    } catch (err) {
      setSending(false);
      const apiErr = err instanceof ApiError ? err : new ApiError(0, "error", "Something went wrong. Try again.");
      if (apiErr.status === 401) fail({ field: true, message: apiErr.message });
      else if (apiErr.status === 429) fail({ field: false, message: apiErr.message, blocked: true });
      else if (BLIP.has(apiErr.status))
        fail({ field: false, message: "We can't reach Ruveqalabs right now. Check your connection, then try again in a minute." });
      else fail({ field: false, message: apiErr.message });
    }
  }

  const fieldError = problem?.field ? problem.message : undefined;
  const hintId = `${id}-hint`;
  const errorId = `${id}-error`;

  return (
    <form noValidate onSubmit={submit} aria-labelledby={`${id}-title`} className="flex flex-col gap-7">
      <div className="flex flex-col gap-2">
        <p className="pt-eyebrow text-accent-fg">Sign in</p>
        <h1 id={`${id}-title`} className="pt-h2 text-fg-primary">
          Welcome to Ruveqalabs
        </h1>
        <p className="type-body text-fg-secondary">Enter the Employee ID your company gave you.</p>
      </div>

      {problem && !problem.field && (
        <p role="alert" className="flex items-start gap-2.5 rounded-[12px] border border-danger-border bg-danger-bg px-4 py-3 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={18} strokeWidth={1.5} className="mt-px shrink-0" />
          {problem.message}
        </p>
      )}

      <div className="flex flex-col gap-2">
        <label htmlFor={`${id}-employee-id`} className="type-label text-fg-secondary">
          Employee ID
        </label>
        <input
          ref={input}
          id={`${id}-employee-id`}
          name="employee_id"
          value={value}
          onChange={(e) => {
            setValue(shape(e.target.value));
            if (problem?.field) setProblem(null);
          }}
          // Shared plant desktops: never offer to save or autofill the ID.
          autoComplete="off"
          autoCapitalize="characters"
          autoCorrect="off"
          spellCheck={false}
          inputMode="text"
          maxLength={LENGTH + 2}
          placeholder="XXXX-XXXX-XXXX"
          disabled={sending}
          autoFocus
          aria-invalid={fieldError ? true : undefined}
          aria-describedby={fieldError ? errorId : hintId}
          className="pt-id-input"
        />
        {fieldError ? (
          <p id={errorId} role="alert" className="flex items-center gap-1.5 type-body-sm text-danger-fg">
            <TriangleAlert aria-hidden size={15} strokeWidth={1.5} className="shrink-0" />
            {fieldError}
          </p>
        ) : (
          <p id={hintId} className="flex justify-between gap-3 type-body-sm text-fg-muted">
            <span>12 letters and numbers, on your ID slip.</span>
            <span aria-hidden className="font-mono tnum">
              {count(value)}/{LENGTH}
            </span>
          </p>
        )}
      </div>

      <button type="submit" disabled={sending || problem?.blocked} className="pt-btn pt-btn-primary w-full">
        {sending ? (
          <>
            <LoaderCircle aria-hidden size={18} strokeWidth={1.75} className="animate-spin" /> Signing in…
          </>
        ) : (
          <>
            Sign in <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
          </>
        )}
      </button>

      <p className="type-body-sm text-fg-muted">
        No Employee ID yet, or lost it? Your plant admin issues them. There&apos;s nothing to register.
      </p>
    </form>
  );
}
