"use client";

import { OctagonX, Upload } from "lucide-react";
import { Loader } from "@/features/portal/loader";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useId, useRef, useState } from "react";

import { num } from "./format";
import { buttonClass } from "@/components/ui/button";
import { apiUpload } from "@/lib/api/client";
import { ApiError, type ImportJob } from "@/lib/api/types";

type Plant = { id: string; name: string };
type Problem = { message: string; importId?: string; number?: string };

const ACCEPT = ".xlsx,.xls,.csv,.txt,.tsv,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

/** Step 1: drop or choose the plant's export. The file is checked as soon as it arrives
 *  (template detection + every row), then the job page shows Map / Validate. */
export function UploadCard({ plants, maxMb }: { plants: Plant[]; maxMb: number }) {
  const id = useId();
  const router = useRouter();
  const input = useRef<HTMLInputElement>(null);
  const [plantId, setPlantId] = useState(plants[0]?.id ?? "");
  const [sending, setSending] = useState<string | null>(null);
  const [over, setOver] = useState(false);
  const [problem, setProblem] = useState<Problem | null>(null);

  async function send(file: File | undefined) {
    if (!file || sending) return;
    if (file.size > maxMb * 1024 * 1024) {
      setProblem({ message: `This file is over ${maxMb} MB. Export one week per file.` });
      return;
    }
    setProblem(null);
    setSending(file.name);
    const form = new FormData();
    form.set("plant_id", plantId);
    form.set("file", file);
    try {
      const job = await apiUpload<ImportJob>("/imports", form);
      router.push(`/imports/${job.id}`);
    } catch (err) {
      setSending(null);
      if (input.current) input.current.value = "";
      const e = err instanceof ApiError ? err : null;
      setProblem({
        message: e?.message ?? "Something went wrong. Try again.",
        importId: typeof e?.body?.import_id === "string" ? e.body.import_id : undefined,
        number: typeof e?.body?.number === "string" ? e.body.number : undefined,
      });
    }
  }

  return (
    <section aria-labelledby={`${id}-t`} className="flex flex-col gap-3">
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
        data-over={over || undefined}
        aria-busy={sending ? true : undefined}
        className="flex flex-col items-center gap-3 rounded-card border border-dashed border-strong bg-surface px-6 py-12 text-center duration-fast data-over:border-accent-fg data-over:bg-accent-subtle"
      >
        {sending ? (
          <div id={`${id}-t`}>
            <Loader text={`Checking ${sending}`} />
          </div>
        ) : (
          <>
            <span className="flex size-10 items-center justify-center rounded-button bg-sunken text-fg-secondary">
              <Upload aria-hidden size={20} strokeWidth={1.5} />
            </span>
            <h2 id={`${id}-t`} className="type-title-3 text-fg-primary">
              Drag the plant&apos;s file here
            </h2>
          </>
        )}
        <p className="max-w-md type-body-sm text-fg-secondary">
          {sending
            ? "Every row is checked. A week's export takes a few seconds."
            : "Any export with a serial number and a time. The first time, you say what its columns hold."}
        </p>
        <div className="mt-1 flex items-center gap-3">
          <button
            type="button"
            disabled={Boolean(sending)}
            onClick={() => input.current?.click()}
            className={buttonClass("primary")}
          >
            Choose file
          </button>
          {plants.length > 1 && (
            <label className="flex items-center gap-2 type-body-sm text-fg-secondary">
              Plant
              <select
                value={plantId}
                onChange={(e) => setPlantId(e.target.value)}
                disabled={Boolean(sending)}
                className="h-control-md rounded-input border border-default bg-sunken px-2 type-body-sm text-fg-primary"
              >
                {plants.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </label>
          )}
        </div>
        <input ref={input} type="file" accept={ACCEPT} className="sr-only" tabIndex={-1} aria-hidden onChange={(e) => void send(e.target.files?.[0])} />
        <p className="type-caption text-fg-muted">Excel or CSV · up to {num(maxMb)} MB · stored in the Mumbai region</p>
      </div>
      {problem && (
        <p role="alert" className="flex items-start gap-2 rounded-input border border-danger-border bg-danger-bg px-3 py-2 type-body-sm text-danger-fg">
          <OctagonX aria-hidden size={16} strokeWidth={1.5} className="mt-px shrink-0" />
          <span>
            {problem.message}{" "}
            {problem.importId && (
              <Link href={`/imports/${problem.importId}`} className="font-semibold underline">
                Open {problem.number ?? "that import"}
              </Link>
            )}
          </span>
        </p>
      )}
    </section>
  );
}
