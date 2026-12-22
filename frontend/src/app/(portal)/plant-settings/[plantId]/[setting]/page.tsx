import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";

import { PlantEditor } from "@/features/admin/plant/editors";
import { noAccess } from "@/features/portal/no-access";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { Me, PlantSettings } from "@/lib/api/types";

export const metadata: Metadata = { title: "Plant settings" };

const KNOWN = ["time-zone", "locations", "defects", "limits", "ids"] as const;

export default async function Page({ params }: { params: Promise<{ plantId: string; setting: string }> }) {
  const { plantId, setting } = await params;
  const which = KNOWN.find((k) => k === setting);
  const me = await apiGet<Me>("/auth/me");
  const access = me.plants.find((p) => p.id === plantId)?.permissions.manage_users;
  if (!which) notFound();
  if (!access) redirect(noAccess("/plants"));
  const s = await apiGetOr404<PlantSettings>(`/plants/${plantId}/settings`);
  return <PlantEditor setting={which} s={s} canEdit={access === "do"} />;
}
