import type { Metadata } from "next";

import { Logo } from "@/components/shell/logo";
import { SignOutButton } from "@/components/shell/sign-out-button";
import { FloorTasks } from "@/features/ncr/floor-tasks";
import { apiGet } from "@/lib/api/server";
import type { FloorTaskList, Me } from "@/lib/api/types";

export const metadata: Metadata = { title: "Floor · Containment" };

/** Floor containment tasks (Figma 6:358). Until tablet enrolment and PIN sign-in (S01i) exist,
 *  floor mode uses the normal sign-in; who may tick follows TICK_CONTAINMENT in the API. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const canTick = me.plants.some((p) => p.permissions.block_stock === "do" || p.permissions.sign_handover === "do");
  const list = canTick ? await apiGet<FloorTaskList>("/floor/tasks") : { items: [] };
  const who = me.user.employee_id ?? me.user.display_name;
  return (
    <>
      <header className="flex h-16 items-center justify-between border-b border-default bg-surface px-6">
        <div className="flex items-center gap-4">
          <Logo />
          <span className="type-floor-body-sm text-fg-secondary">Floor · {me.plants.map((p) => p.name).join(", ")}</span>
        </div>
        <div className="flex items-center gap-4">
          <span className="type-floor-body font-semibold text-fg-primary">{who}</span>
          <SignOutButton />
        </div>
      </header>
      <main id="main" className="mx-auto w-full max-w-4xl px-6 py-6">
        {canTick ? (
          <FloorTasks items={list.items} />
        ) : (
          <p className="type-floor-body text-fg-secondary">Your role can&apos;t tick containment tasks. Ask your supervisor.</p>
        )}
      </main>
    </>
  );
}
