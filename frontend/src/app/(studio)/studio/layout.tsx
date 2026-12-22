import Link from "next/link";

import { btn } from "@/features/ncr/flow-ui";
import { studioPlants } from "@/features/studio/access";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";

/** A role without Studio gets one clear page instead of an error (Figma "27 · No access"). */
export default async function Layout({ children }: { children: React.ReactNode }) {
  if (studioPlants(await apiGet<Me>("/auth/me")).length > 0) return children;
  return (
    <div className="mx-auto flex max-w-[560px] flex-col items-center gap-5 px-8 pt-40 text-center">
      <h1 className="st-title text-fg-primary">Studio is for your IT team</h1>
      <p className="st-body text-fg-secondary">It opens for the people who build and change your MES processes. If that&apos;s your work, ask your plant admin for the MES engineer role.</p>
      <Link href="/dashboard" transitionTypes={["nav-back"]} className={btn.primary}>
        Back to your apps
      </Link>
    </div>
  );
}
