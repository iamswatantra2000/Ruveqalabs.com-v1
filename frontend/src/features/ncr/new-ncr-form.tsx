"use client";

import { LoaderCircle, OctagonX, TriangleAlert } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState } from "react";

import { apiPost } from "@/lib/api/client";
import { ApiError, type Ncr } from "@/lib/api/types";

export type RaisePlant = { id: string; code: string; name: string };

/** Slice 0 New NCR: title and plant only (the API's stub form). On success the list refreshes
 *  from the server, so the new NCR appears at the top with its allocated number. */
export function NewNcrForm({ plants, onClose }: { plants: RaisePlant[]; onClose: () => void }) {
  const id = useId();
  const router = useRouter();
  const titleRef = useRef<HTMLInputElement>(null);
  const [title, setTitle] = useState("");
  const [plantId, setPlantId] = useState(plants[0]?.id ?? "");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<{ field?: "title"; message: string } | null>(null);

  useEffect(() => titleRef.current?.focus(), []);

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const value = title.trim();
    if (value.length < 3) {
      setError({ field: "title", message: "Give the NCR a title of at least 3 characters." });
      titleRef.current?.focus();
      return;
    }
    setSending(true);
    setError(null);
    try {
      await apiPost<Ncr>("/ncrs", { plant_id: plantId, title: value });
      router.refresh();
      onClose();
    } catch (err) {
      setSending(false);
      setError({ message: err instanceof ApiError ? err.message : "Something went wrong. Try again." });
    }
  }

  return (
    <form
      noValidate
      onSubmit={submit}
      onKeyDown={(e) => e.key === "Escape" && !sending && onClose()}
      aria-labelledby={`${id}-title`}
      className="flex flex-col gap-4 rounded-card border border-default bg-surface p-5"
    >
      <h2 id={`${id}-title`} className="type-title-3 text-fg-primary">
        New NCR
      </h2>
      {error && !error.field && (
        <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          {error.message}
        </p>
      )}
      <div className="grid gap-4 sm:grid-cols-[1fr_220px]">
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-t`} className="type-label text-fg-secondary">
            Title
          </label>
          <input
            ref={titleRef}
            id={`${id}-t`}
            value={title}
            maxLength={200}
            disabled={sending}
            placeholder="Cracked BRK-220 brackets"
            aria-invalid={error?.field === "title" ? true : undefined}
            aria-describedby={error?.field === "title" ? `${id}-t-error` : undefined}
            onChange={(e) => setTitle(e.target.value)}
            className="h-control-md rounded-input border border-default bg-sunken px-3 type-body text-fg-primary outline-none duration-fast placeholder:text-fg-muted hover:border-strong focus:border-accent-fg focus:bg-surface focus:shadow-focus disabled:opacity-60 aria-invalid:border-danger-solid"
          />
          {error?.field === "title" && (
            <p id={`${id}-t-error`} className="flex items-center gap-1.5 type-caption text-danger-fg">
              <TriangleAlert aria-hidden size={14} strokeWidth={1.5} className="shrink-0" />
              {error.message}
            </p>
          )}
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-p`} className="type-label text-fg-secondary">
            Plant
          </label>
          <select
            id={`${id}-p`}
            value={plantId}
            disabled={sending || plants.length < 2}
            onChange={(e) => setPlantId(e.target.value)}
            className="h-control-md rounded-input border border-default bg-sunken px-3 type-body text-fg-primary outline-none duration-fast hover:border-strong focus:border-accent-fg focus:shadow-focus disabled:opacity-80"
          >
            {plants.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.code})
              </option>
            ))}
          </select>
        </div>
      </div>
      <p className="type-caption text-fg-muted">
        It starts as a draft. Customer, part, defect and serials are added in the next step.
      </p>
      <div className="flex items-center gap-2">
        <button
          type="submit"
          disabled={sending}
          className="flex h-control-md items-center gap-2 rounded-button bg-accent-bg px-[14px] type-body font-semibold text-fg-on-accent duration-fast hover:bg-accent-hover disabled:cursor-progress disabled:opacity-60"
        >
          {sending && <LoaderCircle aria-hidden size={16} strokeWidth={1.5} className="animate-spin" />}
          {sending ? "Creating…" : "Create NCR"}
        </button>
        <button
          type="button"
          onClick={onClose}
          disabled={sending}
          className="flex h-control-md items-center rounded-button px-[14px] type-body font-semibold text-fg-primary duration-fast hover:bg-sunken disabled:opacity-45"
        >
          Cancel
        </button>
      </div>
    </form>
  );
}
