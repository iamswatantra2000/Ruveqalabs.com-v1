import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { studioPlants } from "@/features/studio/access";
import { StudioCrumbs } from "@/features/studio/crumbs";
import { LoadProcess } from "@/features/studio/load";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Load a process file" };

export default async function Page() {
  const plants = studioPlants(await apiGet<Me>("/auth/me"));
  if (plants.length === 0) notFound();
  return (
    <div className="mx-auto max-w-[704px] px-8 pt-8 pb-16">
      <StudioCrumbs items={[{ label: "Load a process file" }]} />
      <LoadProcess plants={plants.map((p) => ({ id: p.id, name: p.name }))} />
    </div>
  );
}
