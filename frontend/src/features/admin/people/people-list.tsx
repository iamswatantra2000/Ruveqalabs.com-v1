"use client";

import { Check, Copy, KeyRound, Search } from "lucide-react";
import { useRouter } from "next/navigation";
import { useMemo, useRef, useState } from "react";

import { apiPost } from "@/lib/api/client";
import { ApiError, type IssuedEmployeeId, type Person } from "@/lib/api/types";

import { roleName } from "./access";

const DAY = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric", timeZone: "Asia/Kolkata" });

type Dialog =
  | { at: "confirm"; person: Person }
  | { at: "issued"; person: Person; issued: IssuedEmployeeId }
  | null;

function initials(name: string): string {
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] ?? "") + (parts.length > 1 ? (parts.at(-1)?.[0] ?? "") : "")).toUpperCase() || "?";
}

/** People in the admin's plants. Those without an ID come first: handing one out is the
 *  usual job here. Replacing asks first, because it signs the person out everywhere. */
export function PeopleList({ initial, canIssue, meId }: { initial: Person[]; canIssue: boolean; meId: string }) {
  const [people, setPeople] = useState(initial);
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<{ id: string; message: string } | null>(null);
  const [dialog, setDialog] = useState<Dialog>(null);
  const [copied, setCopied] = useState(false);
  const ref = useRef<HTMLDialogElement>(null);
  const router = useRouter();

  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return people
      .filter((p) => !q || [p.display_name, p.employee_id, p.email].some((v) => v?.toLowerCase().includes(q)))
      .sort((a, b) => Number(Boolean(a.login_id_hint)) - Number(Boolean(b.login_id_hint)));
  }, [people, query]);
  const missing = people.filter((p) => !p.login_id_hint).length;

  const open = (d: Dialog) => {
    setDialog(d);
    setCopied(false);
    if (d && !ref.current?.open) ref.current?.showModal();
  };
  const close = () => ref.current?.close();

  async function issue(person: Person) {
    setBusy(person.id);
    setError(null);
    try {
      const issued = await apiPost<IssuedEmployeeId>(`/users/${person.id}/employee-id`);
      setPeople((all) =>
        all.map((p) => (p.id === person.id ? { ...p, login_id_hint: issued.hint, login_id_issued_at: issued.issued_at } : p)),
      );
      open({ at: "issued", person, issued });
    } catch (e) {
      close();
      setError({ id: person.id, message: e instanceof ApiError ? e.message : "Something went wrong. Try again." });
    } finally {
      setBusy(null);
    }
  }

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  }

  const self = dialog?.person.id === meId;

  return (
    <section aria-labelledby="people" className="pt-rise pt-rise-2 flex flex-col gap-5">
      <div className="flex items-center gap-4">
        <h2 id="people" className="type-label text-fg-muted">
          {people.length} {people.length === 1 ? "person" : "people"}
          {missing > 0 && <span className="text-warning-fg"> · {missing} without an ID</span>}
        </h2>
        <label className="relative ml-auto w-full max-w-sm">
          <span className="sr-only">Search people</span>
          <Search aria-hidden size={16} strokeWidth={1.75} className="pointer-events-none absolute top-1/2 left-4 -translate-y-1/2 text-fg-muted" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Name, badge number or email"
            className="pt-field pl-11"
          />
        </label>
      </div>

      <ul className="pt-glass divide-y divide-subtle">
        {shown.map((p) => (
          <li key={p.id} className="flex items-center gap-5 px-6 py-5">
            <span aria-hidden className="flex size-11 shrink-0 items-center justify-center rounded-full bg-accent-subtle type-body-sm font-semibold text-accent-fg">
              {initials(p.display_name)}
            </span>
            <span className="flex min-w-0 flex-1 flex-col gap-1">
              <span className="truncate type-body font-medium text-fg-primary">
                {p.display_name}
                {p.id === meId && <span className="type-body-sm font-normal text-fg-muted"> (you)</span>}
              </span>
              <span className="truncate type-body-sm text-fg-muted">
                {[p.employee_id && `Badge ${p.employee_id}`, ...p.plants.map((pl) => `${pl.plant_code} · ${pl.roles.map(roleName).join(", ")}`)]
                  .filter(Boolean)
                  .join("  ·  ")}
              </span>
              {error?.id === p.id && (
                <span role="alert" className="type-body-sm text-danger-fg">
                  {error.message}
                </span>
              )}
            </span>
            <span className="hidden w-48 shrink-0 flex-col gap-0.5 md:flex">
              {p.login_id_hint ? (
                <>
                  <span className="font-mono type-body-sm text-fg-secondary">•••• {p.login_id_hint}</span>
                  {p.login_id_issued_at && <span className="type-caption text-fg-muted">Issued {DAY.format(new Date(p.login_id_issued_at))}</span>}
                </>
              ) : (
                <span className="w-fit rounded-full border border-warning-border bg-warning-bg px-2.5 py-1 type-caption text-warning-fg">No ID yet</span>
              )}
            </span>
            {canIssue && (
              <span className="w-32 shrink-0 text-right">
                {p.login_id_hint ? (
                  <button type="button" disabled={busy !== null} onClick={() => open({ at: "confirm", person: p })} className="pt-btn pt-btn-ghost pt-btn-sm">
                    Replace
                  </button>
                ) : (
                  <button type="button" disabled={busy !== null} onClick={() => void issue(p)} className="pt-btn pt-btn-primary pt-btn-sm">
                    {busy === p.id ? "Issuing…" : "Issue ID"}
                  </button>
                )}
              </span>
            )}
          </li>
        ))}
        {shown.length === 0 && <li className="px-6 py-10 text-center type-body text-fg-muted">No one matches “{query}”.</li>}
      </ul>

      <dialog
        ref={ref}
        aria-labelledby="people-dialog-title"
        className="pt-dialog"
        onClose={() => {
          if (dialog?.at === "issued" && dialog.person.id === meId) router.replace("/sign-in");
          setDialog(null);
        }}
      >
        {dialog?.at === "confirm" && (
          <div className="flex flex-col gap-6">
            <div className="flex flex-col gap-2">
              <h2 id="people-dialog-title" className="pt-h2 text-fg-primary">
                Replace {self ? "your" : `${dialog.person.display_name}’s`} Employee ID?
              </h2>
              <p className="type-body text-fg-secondary">
                The current ID (ending {dialog.person.login_id_hint}) stops working now, and {self ? "you are" : "they are"} signed out on every
                device. {self ? "Sign in again with the new ID." : "Give them the new ID straight after."}
              </p>
            </div>
            <div className="flex justify-end gap-3">
              <button type="button" onClick={close} className="pt-btn pt-btn-ghost pt-btn-sm">
                Cancel
              </button>
              <button type="button" disabled={busy !== null} onClick={() => void issue(dialog.person)} className="pt-btn pt-btn-primary pt-btn-sm">
                {busy ? "Replacing…" : "Replace ID"}
              </button>
            </div>
          </div>
        )}
        {dialog?.at === "issued" && (
          <div className="flex flex-col gap-6">
            <div className="flex flex-col gap-2">
              <span className="pt-icon size-12">
                <KeyRound aria-hidden size={22} strokeWidth={1.75} />
              </span>
              <h2 id="people-dialog-title" className="pt-h2 text-fg-primary">
                Employee ID for {dialog.person.display_name}
              </h2>
              <p className="type-body text-fg-secondary">This is the only time it is shown. Ruveqalabs keeps just the last 4 characters.</p>
            </div>
            <div className="flex items-center gap-3 rounded-[14px] border border-default bg-sunken px-5 py-4">
              <span className="flex-1 font-mono text-[24px] leading-8 tracking-[0.12em] text-fg-primary select-all">{dialog.issued.employee_id}</span>
              <button type="button" onClick={() => void copy(dialog.issued.employee_id)} className="pt-btn pt-btn-ghost pt-btn-sm">
                {copied ? <Check aria-hidden size={16} /> : <Copy aria-hidden size={16} />}
                {copied ? "Copied" : "Copy"}
              </button>
            </div>
            <div className="flex justify-end">
              <button type="button" onClick={close} className="pt-btn pt-btn-primary pt-btn-sm">
                {self ? "Done, sign me in again" : "Done"}
              </button>
            </div>
          </div>
        )}
      </dialog>
    </section>
  );
}
