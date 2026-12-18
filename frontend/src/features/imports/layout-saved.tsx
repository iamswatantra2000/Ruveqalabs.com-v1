"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type ReactNode } from "react";

import { num } from "./format";
import { btn, FlowHeader, Problem, Spin } from "@/features/ncr/flow-ui";
import { apiPatch } from "@/lib/api/client";
import { ApiError, type ColumnField, type ImportDetail, type NewNames } from "@/lib/api/types";

const WANTED: [string, ColumnField[]][] = [
  ["machines", ["machine"]],
  ["tools", ["tool"]],
  ["material lots", ["lot"]],
  ["measurements", ["measurement"]],
  ["results", ["result", "defect"]],
  ["locations", ["location"]],
];

function list(words: string[]): string {
  const text = words.length > 1 ? `${words.slice(0, -1).join(", ")} and ${words[words.length - 1]}` : (words[0] ?? "");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** After the first load of a layout (Figma "Match your columns" 5): it is saved, and what the file
 *  didn't hold, because that limits what an 8D can find. */
export function LayoutSaved({ job, names, isAdmin, onDetails }: { job: ImportDetail; names: NewNames | null; isAdmin: boolean; onDetails: () => void }) {
  const router = useRouter();
  const [name, setName] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const match = job.match;
  if (!match) return null;
  const held = new Set(match.sheets.filter((s) => !s.skip).flatMap((s) => s.columns.map((c) => c.field)));
  const gone = WANTED.filter(([, fields]) => !fields.some((f) => held.has(f))).map(([w]) => w);
  const fresh = names ? names.locations + names.defects : 0;

  async function rename() {
    if (!name?.trim() || busy) return;
    setBusy(true);
    setProblem(null);
    try {
      await apiPatch(`/imports/${job.id}/layout`, { name });
      setName(null);
      router.refresh();
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }

  const row = (label: string, value: ReactNode, action: ReactNode) => (
    <div className="grid min-h-16 grid-cols-[180px_minmax(0,1fr)_auto] items-center gap-6 px-6 py-3 type-body-sm">
      <span className="font-medium text-fg-primary">{label}</span>
      <span className="text-fg-secondary">{value}</span>
      {action}
    </div>
  );
  const link = "font-medium text-accent-fg hover:underline";
  return (
    <div className="flex flex-col gap-10">
      <FlowHeader crumbs={[{ label: "MES data", href: "/imports" }, { label: "Add a file" }]} eyebrow={`${job.file_name} · ${job.plant_code}`} lead={`${num(match.parts)} ${match.parts === 1 ? "part" : "parts"} added.`} rest="This layout is saved.">
        <button type="button" className={btn.ghost} onClick={onDetails}>
          View import
        </button>
        <Link href="/ncrs/new" className={btn.primary}>
          Raise an NCR
        </Link>
      </FlowHeader>
      <Problem text={problem} />
      <section aria-label="What was saved" className="qi-card fl-list pt-rise pt-rise-2">
        {name === null ? (
          row(
            "Layout",
            match.layout_name,
            <button type="button" className={link} onClick={() => setName(match.layout_name ?? "")}>
              Rename
            </button>,
          )
        ) : (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void rename();
            }}
          >
            {row(
              "Layout",
              <input autoFocus aria-label="Layout name" maxLength={60} value={name} onChange={(e) => setName(e.target.value)} onKeyDown={(e) => e.key === "Escape" && setName(null)} className="pt-field type-body-sm" />,
              <button type="submit" className={btn.primarySm} disabled={busy || !name.trim()}>
                <Spin on={busy} /> Save
              </button>,
            )}
          </form>
        )}
        {gone.length > 0 &&
          row(
            "Not in this file",
            list(gone),
            <Link href="/imports" className={link}>
              Add a file
            </Link>,
          )}
        {fresh > 0 &&
          row(
            "New names",
            `${num(fresh)} to explain${isAdmin ? "" : ". Ask your plant admin."}`,
            isAdmin ? (
              <Link href={`/plant-settings/${job.plant_id}`} className={link}>
                Say what they mean
              </Link>
            ) : null,
          )}
      </section>
    </div>
  );
}
