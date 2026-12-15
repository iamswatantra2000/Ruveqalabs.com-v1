import type { Metadata } from "next";

import { JobView } from "@/features/imports/job-view";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { ImportDetail, Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Import" };

export default async function Page({ params }: { params: Promise<{ importId: string }> }) {
  const { importId } = await params;
  const [me, job] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<ImportDetail>(`/imports/${importId}`)]);
  const canImport = me.plants.some((p) => p.id === job.plant_id && p.permissions.import_data === "do");
  return <JobView job={job} canImport={canImport} />;
}
