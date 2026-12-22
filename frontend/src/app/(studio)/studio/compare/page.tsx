import { ArrowRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { btn } from "@/features/ncr/flow-ui";
import { StudioCrumbs } from "@/features/studio/crumbs";
import { apiGet } from "@/lib/api/server";
import type { StudioLines } from "@/lib/api/types";

export const metadata: Metadata = { title: "Compare two versions" };

/** The stations that have something to compare. With only one, it opens straight away. */
export default async function Page() {
  const { lines } = await apiGet<StudioLines>("/studio/lines");
  const ready = lines.flatMap((l) => l.stations.filter((s) => s.versions > 1).map((s) => ({ ...s, line: l.line, plant: l.plant_code })));
  if (ready.length === 1) redirect(`/studio/stations/${ready[0]!.process_id}/compare`);
  const plants = new Set(ready.map((s) => s.plant)).size > 1;
  return (
    <div className="mx-auto flex max-w-[680px] flex-col gap-8 px-8 pt-8 pb-20">
      <StudioCrumbs items={[{ label: "Compare" }]} />
      {ready.length === 0 ? (
        <div className="flex flex-col items-start gap-5">
          <h1 className="st-title text-fg-primary">Nothing to compare yet</h1>
          <p className="st-body text-fg-secondary">Each station has one version so far. Load a file with an older or newer version of a station, and you can compare the two.</p>
          <Link href="/studio/load" className={btn.primary}>
            Load another version
          </Link>
        </div>
      ) : (
        <>
          <h1 className="st-title text-fg-primary">Which station do you want to compare?</h1>
          <ul className="flex flex-col gap-3">
            {ready.map((s) => (
              <li key={s.process_id}>
                <Link href={`/studio/stations/${s.process_id}/compare`} className="qi-card pt-tile group flex-row! items-center gap-4 px-5 py-4">
                  <span className="flex flex-1 flex-col">
                    <span className="st-body font-semibold text-fg-primary">{s.name}</span>
                    <span className="type-body-sm text-fg-muted">
                      {s.code} · Line {s.line}
                      {plants && ` · ${s.plant}`} · {s.versions} versions
                    </span>
                  </span>
                  <ArrowRight aria-hidden size={18} strokeWidth={1.75} className="pt-arrow text-accent-fg" />
                </Link>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
