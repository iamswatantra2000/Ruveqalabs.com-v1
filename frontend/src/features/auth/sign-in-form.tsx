"use client";

import { LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
import { useRouter } from "next/navigation";
import { useId, useRef, useState } from "react";

import { apiPost } from "@/lib/api/client";
import { ApiError, type Me } from "@/lib/api/types";

type Problem = { field?: "identifier" | "password" | "workspace"; message: string; locked?: boolean };

const isEmail = (v: string) => v.includes("@");

/** Sign in with email or employee ID and a password. An employee ID needs the company's
 *  workspace address too (IDs like QE07 repeat across companies). States: default, missing
 *  field, wrong credentials (one message, never which part), workspace needed, locked, offline,
 *  sending. */
export function SignInForm({ next }: { next: string }) {
  const id = useId();
  const router = useRouter();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [workspace, setWorkspace] = useState("");
  const [sending, setSending] = useState(false);
  const [problem, setProblem] = useState<Problem | null>(null);
  const identifierRef = useRef<HTMLInputElement>(null);
  const passwordRef = useRef<HTMLInputElement>(null);
  const workspaceRef = useRef<HTMLInputElement>(null);

  const value = identifier.trim();
  const needsWorkspace = value.length > 0 && !isEmail(value);

  function fail(p: Problem) {
    setProblem(p);
    const target = { identifier: identifierRef, password: passwordRef, workspace: workspaceRef };
    if (p.field) target[p.field].current?.focus();
  }

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!value) return fail({ field: "identifier", message: "Enter your work email or employee ID." });
    if (needsWorkspace && !workspace.trim())
      return fail({ field: "workspace", message: "Enter your workspace, for example acme." });
    if (!password) return fail({ field: "password", message: "Enter your password." });

    setSending(true);
    setProblem(null);
    try {
      await apiPost<Me>("/auth/sign-in", {
        identifier: value,
        password,
        workspace: needsWorkspace ? workspace.trim().toLowerCase().replace(/\.ruveqalabs\.com$/, "") : undefined,
      });
      router.replace(next);
      router.refresh();
    } catch (err) {
      setSending(false);
      setPassword("");
      const apiErr = err instanceof ApiError ? err : new ApiError(0, "error", "Something went wrong. Try again.");
      if (apiErr.code === "workspace_required") fail({ field: "workspace", message: apiErr.message });
      else if (apiErr.status === 423) fail({ message: apiErr.message, locked: true });
      else if (apiErr.status === 401) fail({ field: "password", message: apiErr.message });
      else fail({ message: apiErr.message });
    }
  }

  const fieldError = (f: Problem["field"]) => (problem && problem.field === f ? problem.message : undefined);

  return (
    <form noValidate onSubmit={submit} aria-labelledby={`${id}-title`} className="flex flex-col gap-4">
      <div>
        <h1 id={`${id}-title`} className="type-title-2 text-fg-primary">
          Sign in
        </h1>
        <p className="mt-1 type-body-sm text-fg-secondary">Use your work email or employee ID.</p>
      </div>

      {problem && !problem.field && (
        <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          {problem.message}
        </p>
      )}

      <Field
        id={`${id}-identifier`}
        label="Email or employee ID"
        inputRef={identifierRef}
        value={identifier}
        onChange={setIdentifier}
        autoComplete="username"
        placeholder="you@yourplant.com or QE07"
        error={fieldError("identifier")}
        disabled={sending}
      />
      {needsWorkspace && (
        <Field
          id={`${id}-workspace`}
          label="Workspace"
          hint="Your company's address, the part before .ruveqalabs.com"
          inputRef={workspaceRef}
          value={workspace}
          onChange={setWorkspace}
          autoComplete="organization"
          placeholder="acme"
          error={fieldError("workspace")}
          disabled={sending}
        />
      )}
      <Field
        id={`${id}-password`}
        label="Password"
        type="password"
        inputRef={passwordRef}
        value={password}
        onChange={setPassword}
        autoComplete="current-password"
        error={fieldError("password")}
        disabled={sending}
      />

      <button
        type="submit"
        disabled={sending || problem?.locked}
        className="mt-1 flex h-control-lg items-center justify-center gap-2 rounded-button bg-accent-bg px-4 type-body font-semibold text-fg-on-accent duration-fast hover:bg-accent-hover disabled:cursor-not-allowed disabled:opacity-45"
      >
        {sending && <LoaderCircle aria-hidden size={16} strokeWidth={1.5} className="animate-spin" />}
        {sending ? "Signing in…" : "Sign in"}
      </button>
      <p className="type-caption text-fg-muted">Forgot your password? Ask your plant admin to reset it.</p>
    </form>
  );
}

type FieldProps = {
  id: string;
  label: string;
  hint?: string;
  value: string;
  onChange: (v: string) => void;
  inputRef: React.RefObject<HTMLInputElement | null>;
  type?: "text" | "password";
  autoComplete: string;
  placeholder?: string;
  error?: string;
  disabled?: boolean;
};

function Field({ id, label, hint, value, onChange, inputRef, type = "text", autoComplete, placeholder, error, disabled }: FieldProps) {
  const describedBy = error ? `${id}-error` : hint ? `${id}-hint` : undefined;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="type-label text-fg-secondary">
        {label}
      </label>
      <input
        ref={inputRef}
        id={id}
        type={type}
        value={value}
        autoComplete={autoComplete}
        autoCapitalize="none"
        spellCheck={false}
        placeholder={placeholder}
        disabled={disabled}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy}
        onChange={(e) => onChange(e.target.value)}
        className="h-control-lg rounded-input border border-default bg-sunken px-3 type-body text-fg-primary outline-none duration-fast placeholder:text-fg-muted hover:border-strong focus:border-accent-fg focus:bg-surface focus:shadow-focus disabled:opacity-60 aria-invalid:border-danger-solid"
      />
      {error ? (
        <p id={`${id}-error`} className="flex items-center gap-1.5 type-caption text-danger-fg">
          <TriangleAlert aria-hidden size={14} strokeWidth={1.5} className="shrink-0" />
          {error}
        </p>
      ) : (
        hint && (
          <p id={`${id}-hint`} className="type-caption text-fg-muted">
            {hint}
          </p>
        )
      )}
    </div>
  );
}
