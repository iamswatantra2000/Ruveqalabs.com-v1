import Link from "next/link";

import { Logo } from "./logo";
import { SignOutButton } from "./sign-out-button";
import { ThemeSwitch } from "./theme-switch";
import type { Me } from "@/lib/api/types";
import type { Theme } from "@/lib/theme";

function initials(name: string): string {
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] ?? "") + (parts.length > 1 ? (parts.at(-1)?.[0] ?? "") : "")).toUpperCase() || "?";
}

/** Portal top bar: logo (to the dashboard) | company | docs, theme, person, sign out. Nothing else:
 *  the portal pages carry one decision each (Hick). */
export function PortalBar({ me, theme }: { me: Me; theme: Theme }) {
  return (
    <header className="pt-bar sticky top-0 z-10" style={{ viewTransitionName: "portal-bar" }}>
      <div className="mx-auto flex h-[72px] max-w-[1120px] items-center gap-5 px-8">
        <Logo />
        <span aria-hidden className="h-6 w-px bg-default" />
        <span className="truncate type-body-sm text-fg-secondary">{me.tenant.name}</span>
        <div className="ml-auto flex items-center gap-4">
          <Link href="/docs" className="flex min-h-11 items-center px-2 type-body-sm text-fg-secondary duration-fast hover:text-fg-primary">
            Docs
          </Link>
          <ThemeSwitch initial={theme} />
          <span aria-hidden className="h-6 w-px bg-default" />
          <span className="flex items-center gap-2.5" title={me.user.display_name}>
            <span aria-hidden className="flex size-9 items-center justify-center rounded-full bg-accent-subtle type-caption font-semibold text-accent-fg">
              {initials(me.user.display_name)}
            </span>
            <span className="hidden type-body-sm font-medium text-fg-primary lg:block">{me.user.display_name}</span>
          </span>
          <SignOutButton />
        </div>
      </div>
    </header>
  );
}
