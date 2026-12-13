import { cookies } from "next/headers";
import Link from "next/link";

import { DeviceGate } from "@/components/shell/device-gate";
import { Logo } from "@/components/shell/logo";
import { ThemeSwitch } from "@/components/shell/theme-switch";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

/** Sign-in screens: the landing look (glows, glass) in both themes, one centred card, the audit
 *  promise underneath. Desktop and tablet only. */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  return (
    <DeviceGate>
      <div className="pt flex flex-col">
        <div aria-hidden className="pt-stage" />
        <header className="mx-auto flex h-[72px] w-full max-w-[1120px] items-center justify-between px-8">
          <Logo href="/" />
          <ThemeSwitch initial={theme} />
        </header>
        <div className="flex flex-1 flex-col items-center justify-center px-8 pb-16">
          <main id="main" className="pt-glass pt-rise w-full max-w-[460px] p-10">
            {children}
          </main>
          <p className="mt-6 max-w-[460px] text-center type-caption text-fg-muted">
            Every sign-in is recorded in your company&apos;s audit trail.{" "}
            <Link href="/" className="underline-offset-2 hover:text-fg-secondary hover:underline">
              Back to ruveqalabs.com
            </Link>
          </p>
        </div>
      </div>
    </DeviceGate>
  );
}
