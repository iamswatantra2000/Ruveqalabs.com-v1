import Link from "next/link";

import { day, dayTime, num } from "./format";
import type { PlantHealth } from "@/lib/api/types";

/** What MES data a plant has, so a QE knows whether an investigation can start. */
export function DataHealthCard({ plant }: { plant: PlantHealth }) {
  const has = plant.parts > 0;
  const rows: [string, React.ReactNode][] = has
    ? [
        ["Covered", plant.first_at && plant.last_at ? `${day(plant.first_at, plant.time_zone)} – ${day(plant.last_at, plant.time_zone)}` : "—"],
        ...(plant.lots ? ([["Lots", num(plant.lots)], ["Pieces", num(plant.parts)]] as [string, string][]) : ([["Parts", num(plant.parts)]] as [string, string][])),
        ["Stations", plant.stations.join(", ") || "—"],
        ["Genealogy links", num(plant.rows.material_consumption ?? 0)],
        ["Inspections", num(plant.rows.quality_results ?? 0)],
      ]
    : [];
  return (
    <section aria-labelledby={`health-${plant.plant_id}`} className="flex flex-col gap-3 app-card p-4">
      <div className="flex items-center justify-between gap-2">
        <h2 id={`health-${plant.plant_id}`} className="type-label text-fg-muted">
          Data health · {plant.plant_name}
        </h2>
        <span
          className={`inline-flex h-6 items-center rounded-full border px-2 type-caption font-medium ${
            has ? "border-success-border bg-success-bg text-success-fg" : "border-warning-border bg-warning-bg text-warning-fg"
          }`}
        >
          {has ? "Data loaded" : "No data yet"}
        </span>
      </div>
      {has ? (
        <dl className="flex flex-col">
          {plant.last_import?.loaded_at && (
            <Row label="Last import">
              <Link href={`/imports/${plant.last_import.id}`} className="hover:text-accent-fg hover:underline">
                {plant.last_import.number} · {dayTime(plant.last_import.loaded_at, plant.time_zone)}
              </Link>
            </Row>
          )}
          {rows.map(([label, value]) => (
            <Row key={label} label={label}>
              {value}
            </Row>
          ))}
        </dl>
      ) : (
        <p className="type-body-sm text-fg-secondary">Upload the plant&apos;s MES export to start investigating with real data.</p>
      )}
    </section>
  );
}

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-b border-subtle py-2 last:border-b-0">
      <dt className="type-body-sm text-fg-secondary">{label}</dt>
      <dd className="text-right type-body-sm font-medium text-fg-primary tnum">{children}</dd>
    </div>
  );
}
