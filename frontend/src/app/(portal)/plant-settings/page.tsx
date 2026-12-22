import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { SettingsHeader } from "@/features/admin/plant/shell";
import { noAccess } from "@/features/portal/no-access";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Plant settings" };

/** One plant goes straight to its settings; several are a short list. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const plants = me.plants.filter((p) => p.permissions.manage_users);
  if (!plants.length) redirect(noAccess("/plants"));
  if (plants.length === 1) redirect(`/plant-settings/${plants[0]!.id}`);
  return (
    <div className="flex flex-col gap-10">
      <SettingsHeader plant={me.tenant.name} lead="Which plant?" />
      <ul className="qi-card fl-list pt-rise pt-rise-2">
        {plants.map((p) => (
          <li key={p.id}>
            <Link href={`/plant-settings/${p.id}`} transitionTypes={["nav-forward"]} className="flex min-h-[76px] items-center gap-6 px-8 duration-fast hover:bg-sunken">
              <span className="min-w-0 flex-1 truncate type-body font-semibold text-fg-primary">{p.name}</span>
              <span className="type-body-sm text-fg-muted">{p.code}</span>
              <ChevronRight aria-hidden size={18} strokeWidth={1.75} className="text-fg-muted" />
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
