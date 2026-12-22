"use client";

import { ArrowRight, FileUp } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";

import { btn, Problem, Spin } from "@/features/ncr/flow-ui";
import { apiUpload } from "@/lib/api/client";
import { ApiError, type StudioPastParts, type StudioStation } from "@/lib/api/types";
import { day } from "@/lib/plant-time";

/** Two versions of one station, and the past parts to run through both (Figma "7 · Choose
 *  versions"). The two newest are already picked, so most people only press Compare. */
export function ChooseVersions({ st, picked }: { st: StudioStation; picked: { before?: string; after?: string } }) {
  const router = useRouter();
  const known = (id: string | undefined) => st.versions.find((v) => v.id === id)?.id;
  const [before, setBefore] = useState(known(picked.before) ?? st.versions[1]!.id);
  const [after, setAfter] = useState(known(picked.after) ?? st.versions[0]!.id);
  const [past, setPast] = useState<StudioPastParts | null>(st.past_parts);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const same = before === after;

  async function load(file: File | undefined) {
    if (!file) return;
    setBusy(true);
    setProblem(null);
    const form = new FormData();
    form.set("file", file);
    try {
      setPast(await apiUpload<StudioPastParts>(`/studio/stations/${st.process_id}/parts`, form));
    } catch (e) {
      setProblem(e instanceof ApiError ? e.message : "The file couldn't be loaded. Try again.");
    }
    setBusy(false);
  }

  const pick = (label: string, value: string, set: (id: string) => void) => (
    <label className="relative flex flex-col gap-2 rounded-[16px] border border-default bg-surface px-5 py-4">
      <span aria-hidden className="absolute top-1/2 -left-[41px] size-[18px] -translate-y-1/2 rounded-full bg-accent-bg" />
      <span className="type-body-sm text-fg-muted">{label}</span>
      <select className="pt-field st-body font-semibold" value={value} onChange={(e) => set(e.target.value)}>
        {st.versions.map((v) => (
          <option key={v.id} value={v.id}>
            Version {v.number} · {v.file_name}
          </option>
        ))}
      </select>
    </label>
  );

  return (
    <form
      className="flex flex-col gap-8"
      onSubmit={(e) => {
        e.preventDefault();
        router.push(`/studio/stations/${st.process_id}/compare?before=${before}&after=${after}`);
      }}
    >
      <div className="relative ml-12 flex flex-col gap-4">
        <span aria-hidden className="absolute top-[25%] bottom-[25%] -left-[34px] w-1 bg-accent-bg" />
        {pick("Before", before, setBefore)}
        {pick("After", after, setAfter)}
      </div>

      <section aria-labelledby="past" className="ml-12 flex flex-col gap-3">
        <h2 id="past" className="st-heading text-fg-primary">
          Try both on past parts
        </h2>
        <input
          ref={input}
          type="file"
          accept=".csv,text/csv"
          className="sr-only"
          tabIndex={-1}
          aria-hidden
          onChange={(e) => {
            void load(e.target.files?.[0]);
            e.target.value = "";
          }}
        />
        {past ? (
          <p className="st-body text-fg-secondary" role="status">
            {past.parts.toLocaleString("en-US")} parts, {day(past.first_at, st.time_zone)} to {day(past.last_at, st.time_zone)}, will run through both versions.{" "}
            <button type="button" className="font-semibold text-accent-fg hover:underline" disabled={busy} onClick={() => input.current?.click()}>
              Use other parts
            </button>
          </p>
        ) : (
          <>
            <p className="st-body text-fg-secondary">Then you see what a change does, not only that it changed. Load a CSV with the columns serial, time and the readings of this station.</p>
            <button type="button" className={`${btn.ghostSm} self-start`} disabled={busy} onClick={() => input.current?.click()}>
              <FileUp aria-hidden size={16} strokeWidth={1.75} /> Load past parts
            </button>
          </>
        )}
        {busy && (
          <p role="status" className="flex items-center gap-2 type-body-sm text-fg-muted">
            <Spin /> Reading the parts
          </p>
        )}
        <Problem text={problem} />
      </section>

      <div className="ml-12 flex items-center gap-4">
        <button type="submit" className={btn.primary} disabled={same || busy}>
          Compare <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
        </button>
        {same ? (
          <p role="status" className="type-body-sm text-fg-secondary">
            Pick two different versions.
          </p>
        ) : (
          <Link href={`/studio/stations/${st.process_id}`} className="type-body-sm font-semibold text-accent-fg hover:underline">
            Back to the station
          </Link>
        )}
      </div>
    </form>
  );
}
