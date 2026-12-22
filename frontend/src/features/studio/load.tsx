"use client";

import { ArrowRight, Check, FileUp, FileX } from "lucide-react";
import Link from "next/link";
import { useRef, useState } from "react";

import { btn } from "@/features/ncr/flow-ui";
import { Loader } from "@/features/portal/loader";
import { apiUpload } from "@/lib/api/client";
import { ApiError, type StudioLoaded } from "@/lib/api/types";

type State = { at: "pick" } | { at: "reading"; name: string } | { at: "done"; name: string; got: StudioLoaded } | { at: "failed"; title: string; text: string };

const TITLE: Record<string, string> = {
  file_stops: "This file stops halfway",
  file_damaged: "This file is damaged",
  not_a_process: "This isn't a process file",
  unsafe_file: "This file can't be opened safely",
  station_unclear: "One station isn't clear",
  too_many_steps: "This file is too big",
  file_too_large: "This file is too big",
  offline: "No connection",
};
const plural = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;

/** Load a process file: pick, wait, and see what came in or what went wrong and what to do. */
export function LoadProcess({ plants }: { plants: { id: string; name: string }[] }) {
  const [state, setState] = useState<State>({ at: "pick" });
  const [plant, setPlant] = useState(plants[0]!.id);
  const [over, setOver] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  async function send(file: File | undefined) {
    if (!file) return;
    setState({ at: "reading", name: file.name });
    const form = new FormData();
    form.set("plant_id", plant);
    form.set("file", file);
    try {
      setState({ at: "done", name: file.name, got: await apiUpload<StudioLoaded>("/studio/files", form) });
    } catch (e) {
      const err = e instanceof ApiError ? e : null;
      setState({ at: "failed", title: TITLE[err?.code ?? ""] ?? "The file couldn't be loaded", text: err?.message ?? "Something went wrong on our side. Try again in a minute." });
    }
  }

  const picker = (
    <input
      ref={input}
      type="file"
      accept=".xml,text/xml,application/xml"
      className="sr-only"
      tabIndex={-1}
      aria-hidden
      onChange={(e) => {
        void send(e.target.files?.[0]);
        e.target.value = "";
      }}
    />
  );

  if (state.at === "reading") return <Loader size="page" text={`Reading ${state.name}`} />;

  if (state.at === "failed")
    return (
      <div role="alert" className="mx-auto flex max-w-[560px] flex-col items-center gap-5 pt-16 text-center">
        {picker}
        <FileX aria-hidden size={44} strokeWidth={1.25} className="text-fg-secondary" />
        <h1 className="st-title text-fg-primary">{state.title}</h1>
        <p className="st-body text-fg-secondary">{state.text}</p>
        <button type="button" className={btn.primary} onClick={() => input.current?.click()}>
          Load another file
        </button>
      </div>
    );

  if (state.at === "done") {
    const { stations } = state.got;
    const fresh = stations.filter((s) => s.new).length;
    const one = stations.length === 1 ? stations[0] : null;
    return (
      <div className="mx-auto flex max-w-[560px] flex-col items-center gap-6 pt-16 text-center">
        <span className="flex size-14 items-center justify-center rounded-full bg-accent-subtle text-accent-fg">
          <Check aria-hidden size={28} strokeWidth={2} />
        </span>
        <div role="status" className="flex flex-col gap-2">
          <h1 className="st-title text-fg-primary">
            {fresh ? `${plural(stations.length, "station")}, ${plural(stations.reduce((n, s) => n + s.steps, 0), "step")}` : "You already have this version"}
          </h1>
          <p className="st-body text-fg-secondary">
            {fresh === stations.length
              ? `Everything in ${state.name} was read.`
              : fresh
                ? `${plural(fresh, "station")} changed. The others are the same as before.`
                : "Nothing in this file is new, so nothing was added."}
          </p>
        </div>
        <Link href={one ? `/studio/stations/${one.process_id}` : "/studio/lines"} className={btn.primary}>
          {one ? `Open ${one.name}` : "See the stations"} <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto flex max-w-[640px] flex-col gap-8 pt-8">
      {picker}
      <header className="flex flex-col gap-2">
        <h1 className="st-title text-fg-primary">Load a process file</h1>
        <p className="st-body text-fg-secondary">Export the process from your MES, then drop the file here. Studio only reads it. Your MES stays as it is.</p>
      </header>
      {plants.length > 1 && (
        <label className="flex flex-col gap-2 type-body-sm font-medium text-fg-primary">
          Which plant is it from?
          <select className="pt-field st-body" value={plant} onChange={(e) => setPlant(e.target.value)}>
            {plants.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
      )}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setOver(false);
          void send(e.dataTransfer.files[0]);
        }}
        className={`flex flex-col items-center gap-5 rounded-[16px] border-[1.5px] border-dashed px-8 py-14 duration-fast ${over ? "border-accent-bg bg-accent-subtle" : "border-strong bg-surface"}`}
      >
        <FileUp aria-hidden size={32} strokeWidth={1.5} className="text-accent-fg" />
        <p className="st-body text-fg-secondary">Drop the file here, or</p>
        <button type="button" className={btn.primary} onClick={() => input.current?.click()}>
          Choose a file
        </button>
        <p className="type-body-sm text-fg-muted">XML, up to 5 MB</p>
      </div>
    </div>
  );
}
