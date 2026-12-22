import Image from "next/image";
import Link from "next/link";

import logoDark from "../../../../design-system/rlabs-studio/logos/rlabs-studio-horizontal-dark.svg";
import logoLight from "../../../../design-system/rlabs-studio/logos/rlabs-studio-horizontal-light.svg";
import { SignOutButton } from "@/components/shell/sign-out-button";
import { ThemeSwitch } from "@/components/shell/theme-switch";
import type { Me } from "@/lib/api/types";
import type { Theme } from "@/lib/theme";

/** Studio's top bar: the same place for the same things as the portal's, with Studio's logo and
 *  one clear way back to the other apps. */
export function StudioBar({ me, theme }: { me: Me; theme: Theme }) {
  const size = { width: 156, height: Math.round((156 * 150) / 600) };
  return (
    <header className="pt-bar sticky top-0 z-20">
      <div className="flex h-[72px] items-center gap-5 px-8">
        <Link href="/studio" aria-label="Rlabs Studio, home" className="flex items-center rounded-button p-1 duration-fast hover:bg-sunken">
          <Image src={logoDark} alt="" {...size} style={{ height: "auto" }} priority unoptimized className="hidden dark:block" />
          <Image src={logoLight} alt="" {...size} style={{ height: "auto" }} priority unoptimized className="block dark:hidden" />
        </Link>
        <span aria-hidden className="h-6 w-px bg-default" />
        <span className="truncate type-body-sm text-fg-secondary">{me.tenant.name}</span>
        <div className="ml-auto flex items-center gap-4">
          <Link href="/dashboard" transitionTypes={["nav-back"]} className="flex min-h-11 items-center px-2 type-body-sm text-fg-secondary duration-fast hover:text-fg-primary">
            All apps
          </Link>
          <ThemeSwitch initial={theme} />
          <span aria-hidden className="h-6 w-px bg-default" />
          <span className="hidden type-body-sm font-medium text-fg-primary lg:block">{me.user.display_name}</span>
          <SignOutButton />
        </div>
      </div>
    </header>
  );
}
