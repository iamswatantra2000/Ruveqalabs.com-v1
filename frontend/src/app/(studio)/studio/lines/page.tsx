import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { btn, Tag } from "@/features/ncr/flow-ui";
import { StudioCrumbs } from "@/features/studio/crumbs";
import { apiGet } from "@/lib/api/server";
import type { StudioLines } from "@/lib/api/types";

export const metadata: Metadata = { title: "Stations" };

/** Every line as one line with its stations on it (Figma "4 · Line overview"). */
export default async function Page() {
  const { lines } = await apiGet<StudioLines>("/studio/lines");
  if (lines.length === 0) redirect("/studio");
  const many = new Set(lines.map((l) => l.plant_id)).size > 1;
  return (
    <div className="mx-auto flex max-w-[1312px] flex-col gap-14 px-8 pt-8 pb-20">
      <div className="flex flex-col gap-5">
        <StudioCrumbs items={[{ label: "Stations" }]} />
        <header className="flex items-end justify-between gap-8">
          <div className="flex flex-col gap-2">
            <h1 className="st-title text-fg-primary">Pick a station</h1>
            <p className="st-body text-fg-secondary">You&apos;ll see how it works, step by step.</p>
          </div>
          <Link href="/studio/load" className={btn.ghostSm}>
            Load a file
          </Link>
        </header>
      </div>
      {lines.map((l) => (
        <section key={l.plant_id + l.line} aria-label={`Line ${l.line}`} className="flex flex-col gap-6">
          <h2 className="st-heading text-fg-primary">
            Line {l.line} <span className="text-fg-muted">{many && `· ${l.plant_code}`}</span>
          </h2>
          <ul className="grid grid-cols-[repeat(auto-fill,minmax(212px,1fr))] gap-y-8">
            {l.stations.map((s) => (
              <li key={s.process_id} className="group/stop relative flex flex-col gap-6 pr-5">
                <span aria-hidden className="absolute top-[11px] right-0 left-0 h-1.5 bg-accent-bg group-last/stop:right-5 group-last/stop:rounded-r-full" />
                <span aria-hidden className={`relative size-7 rounded-full border-4 border-canvas ${s.findings ? "bg-[var(--warning-solid)]" : "bg-accent-bg"}`} />
                <Link href={`/studio/stations/${s.process_id}`} className="qi-card pt-tile gap-1 px-5 py-4">
                  <span className="type-caption text-fg-muted">{s.code}</span>
                  <span className="st-heading text-fg-primary">{s.name}</span>
                  <span className="type-body-sm text-fg-secondary">
                    {s.steps} steps · version {s.version}
                  </span>
                  <span className="pt-2">{s.findings ? <Tag tone="warning">! {s.findings} to look at</Tag> : <Tag tone="success">✓ Nothing found</Tag>}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
