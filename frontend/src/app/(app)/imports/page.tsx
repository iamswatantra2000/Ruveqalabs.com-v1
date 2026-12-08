import type { Metadata } from "next";
import Link from "next/link";

import { DataHealthCard } from "@/features/imports/data-health-card";
import { dayTime, fileSize, num } from "@/features/imports/format";
import { ImportStatusChip } from "@/features/imports/import-status";
import { Stepper } from "@/features/imports/stepper";
import { UploadCard } from "@/features/imports/upload-card";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, ImportList, Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Import MES data" };

const MAX_MB = 50; // backend import_max_mb

/** S06 step 1 (Figma 10:689): upload, recent imports, data health. */
export default async function Page() {
  const [me, list, health] = await Promise.all([
    apiGet<Me>("/auth/me"),
    apiGet<ImportList>("/imports"),
    apiGet<DataHealth>("/imports/health"),
  ]);
  const importPlants = me.plants.filter((p) => p.permissions.import_data === "do").map(({ id, name }) => ({ id, name }));
  const last = list.items.find((i) => i.status === "loaded");
  return (
    <div className="flex flex-col gap-5">
      <div>
        <p className="type-label text-fg-muted">Data · Import</p>
        <h1 className="type-title-1 text-fg-primary">Import MES data</h1>
        <p className="mt-1 type-body-sm text-fg-secondary">
          {me.plants.map((p) => p.name).join(", ")}
          {last?.loaded_at ? ` · last import ${dayTime(last.loaded_at)}` : " · nothing imported yet"}
        </p>
      </div>
      {importPlants.length > 0 && <Stepper current={0} />}

      <div className="grid gap-5 lg:grid-cols-[1fr_340px]">
        {importPlants.length > 0 ? (
          <UploadCard plants={importPlants} maxMb={MAX_MB} />
        ) : (
          <p className="rounded-card border border-subtle bg-surface p-6 type-body-sm text-fg-secondary">
            Your role can see imports here but not upload them. Ask a quality engineer or your admin.
          </p>
        )}
        <div className="flex flex-col gap-3">
          {health.plants.map((p) => (
            <DataHealthCard key={p.plant_id} plant={p} />
          ))}
        </div>
      </div>

      <section aria-labelledby="recent" className="flex flex-col gap-3">
        <h2 id="recent" className="type-title-3 text-fg-primary">
          Recent imports
        </h2>
        {list.items.length === 0 ? (
          <p className="type-body-sm text-fg-secondary">No imports yet.</p>
        ) : (
          <div className="overflow-x-auto rounded-card border border-subtle bg-surface">
            <table className="w-full border-collapse text-left">
              <thead>
                <tr className="border-b border-subtle">
                  {["Import", "When", "File", "Rows", "Plant", "Status"].map((h) => (
                    <th key={h} scope="col" className={`px-3 py-2 type-label text-fg-muted ${h === "Rows" ? "text-right" : ""}`}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {list.items.map((j) => (
                  <tr key={j.id} className="border-b border-subtle duration-fast last:border-b-0 hover:bg-sunken">
                    <td className="px-3 py-2.5">
                      <Link href={`/imports/${j.id}`} className="type-id text-fg-primary hover:text-accent-fg hover:underline">
                        {j.number}
                      </Link>
                    </td>
                    <td className="px-3 py-2.5 type-body-sm whitespace-nowrap text-fg-secondary tnum">{dayTime(j.created_at)}</td>
                    <td className="px-3 py-2.5 type-body-sm text-fg-primary">
                      <span className="font-mono">{j.file_name}</span> <span className="text-fg-muted">· {fileSize(j.file_size)}</span>
                    </td>
                    <td className="px-3 py-2.5 text-right type-body-sm text-fg-secondary tnum">{num(j.summary.rows_checked)}</td>
                    <td className="px-3 py-2.5 type-body-sm text-fg-secondary">{j.plant_code}</td>
                    <td className="px-3 py-2.5">
                      <ImportStatusChip status={j.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
