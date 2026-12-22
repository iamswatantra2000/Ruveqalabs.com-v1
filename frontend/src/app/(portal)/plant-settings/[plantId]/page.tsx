import { ChevronRight, Lock } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import type { Setting } from "@/features/admin/plant/editors";
import { SettingsHeader } from "@/features/admin/plant/shell";
import { num } from "@/features/ncr/ui";
import { noAccess } from "@/features/portal/no-access";
import { apiGet, apiGetOr404 } from "@/lib/api/server";
import type { Me, PlantSettings } from "@/lib/api/types";
import { time } from "@/lib/plant-time";

export const metadata: Metadata = { title: "Plant settings" };

const many = (n: number, one: string) => `${num(n)} ${one}${n === 1 ? "" : "s"}`;

/** Everything the app knows about how this plant writes things, and what is still missing. */
export default async function Page({ params }: { params: Promise<{ plantId: string }> }) {
  const { plantId } = await params;
  const me = await apiGet<Me>("/auth/me");
  if (!me.plants.some((p) => p.id === plantId && p.permissions.manage_users)) redirect(noAccess("/plants"));
  const s = await apiGetOr404<PlantSettings>(`/plants/${plantId}/settings`);

  /** Names in the data that nobody explained come first: they are what is left to do. */
  const names = (all: { known: boolean }[], one: string) => {
    const left = all.filter((x) => !x.known).length;
    return left ? `${many(left, `new ${one}`)} to explain` : all.length ? many(all.length, one) : "From your first file";
  };
  const locations = s.locations.map((x) => ({ known: x.meaning !== null }));
  const defects = s.defects.map((x) => ({ known: x.name !== null }));
  const todo = [...locations, ...defects].some((x) => !x.known);
  const done = !todo && locations.length > 0 && defects.length > 0 && s.limits.length > 0 && Boolean(s.serial_example && s.staff_id_example);
  const rows: { id: Setting; label: string; value: string; set: boolean; todo?: boolean }[] = [
    { id: "time-zone", label: "Time zone", value: s.time_zone_locked ? `${s.time_zone} · locked, data is loaded` : `${s.time_zone} · ${time(new Date(), s.time_zone)} now`, set: true },
    { id: "locations", label: "Locations", value: names(locations, "name"), set: locations.length > 0, todo: locations.some((x) => !x.known) },
    { id: "defects", label: "Defect codes", value: names(defects, "code"), set: defects.length > 0, todo: defects.some((x) => !x.known) },
    { id: "limits", label: "Limits", value: s.limits.length ? many(s.limits.length, "limit") : "None yet", set: s.limits.length > 0 },
    { id: "ids", label: "Serial and staff IDs", value: [s.serial_example, s.staff_id_example].filter(Boolean).join(" · ") || "Any format", set: Boolean(s.serial_example || s.staff_id_example) },
  ];
  return (
    <div className="flex flex-col gap-10">
      <SettingsHeader plant={s.plant_name} lead={done ? `${s.plant_name} is set up.` : `${s.plant_name} is ready to use.`} rest={done ? undefined : todo ? "Some names are new." : "The rest can wait."} />
      <ul className="qi-card fl-list pt-rise pt-rise-2">
        {rows.map((r) => {
          const locked = r.id === "time-zone" && s.time_zone_locked;
          return (
            <li key={r.id}>
              <Link href={`/plant-settings/${s.plant_id}/${r.id}`} transitionTypes={["nav-forward"]} className="flex min-h-[76px] items-center gap-6 px-8 duration-fast hover:bg-sunken">
                <span className="w-60 shrink-0 type-body font-semibold text-fg-primary">{r.label}</span>
                <span className={`min-w-0 flex-1 truncate type-body-sm tnum ${r.todo ? "font-medium text-accent-fg" : r.set ? "text-fg-secondary" : "text-fg-muted"}`}>{r.value}</span>
                {locked ? <Lock aria-hidden size={18} strokeWidth={1.75} className="text-fg-muted" /> : <ChevronRight aria-hidden size={18} strokeWidth={1.75} className="text-fg-muted" />}
              </Link>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
