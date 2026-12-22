import type { Metadata } from "next";

import { StationView } from "@/features/studio/station";
import { apiGetOr404 } from "@/lib/api/server";
import type { StudioStation } from "@/lib/api/types";

export const metadata: Metadata = { title: "Explain a station" };

type Props = { params: Promise<{ id: string }>; searchParams: Promise<{ version?: string; step?: string }> };

export default async function Page({ params, searchParams }: Props) {
  const [{ id }, { version, step }] = await Promise.all([params, searchParams]);
  const q = version ? `?version=${encodeURIComponent(version)}` : "";
  const st = await apiGetOr404<StudioStation>(`/studio/stations/${encodeURIComponent(id)}${q}`);
  return <StationView key={st.version.id} st={st} start={step ?? null} />;
}
