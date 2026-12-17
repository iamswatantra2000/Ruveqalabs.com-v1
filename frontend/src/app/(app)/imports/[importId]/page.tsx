import type { Metadata } from "next";

import { JobView } from "@/features/imports/job-view";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { ImportDetail, Me, NewNames } from "@/lib/api/types";

export const metadata: Metadata = { title: "Import" };

export default async function Page({ params }: { params: Promise<{ importId: string }> }) {
  const { importId } = await params;
  const [me, job] = await Promise.all([apiGet<Me>("/auth/me"), apiGetOr404<ImportDetail>(`/imports/${importId}`)]);
  const canImport = me.plants.some((p) => p.id === job.plant_id && p.permissions.import_data === "do");
  const isAdmin = me.plants.some((p) => p.id === job.plant_id && p.permissions.manage_users === "do");
  const names = job.status === "loaded" ? await apiGet<NewNames>(`/plants/${job.plant_id}/new-names`) : null;
  return <JobView job={job} canImport={canImport} names={names} isAdmin={isAdmin} />;
}
