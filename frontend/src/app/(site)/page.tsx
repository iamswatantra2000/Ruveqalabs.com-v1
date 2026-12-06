import { DatabaseZap, ScanSearch, ShieldCheck } from "lucide-react";
import type { Metadata } from "next";
import { cookies } from "next/headers";
import Image from "next/image";

import logoDark from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-dark.svg";
import logoLight from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-light.svg";
import { ThemeSwitch } from "@/components/shell/theme-switch";
import { Backdrop } from "@/features/waitlist/backdrop";
import { LogoIntro } from "@/features/waitlist/logo-intro";
import { SiteMotion } from "@/features/waitlist/site-motion";
import { WaitlistForm } from "@/features/waitlist/waitlist-form";
import { THEME_COOKIE, parseTheme } from "@/lib/theme";

export const metadata: Metadata = {
  title: { absolute: "Ruveqalabs · Join the waitlist" },
  description:
    "Root cause from your MES data, with the evidence attached. Ruveqalabs drafts the 8D; your quality engineer decides.",
};

const PILLARS = [
  { Icon: DatabaseZap, label: "MES data" },
  { Icon: ScanSearch, label: "Cited records" },
  { Icon: ShieldCheck, label: "Engineer sign-off" },
];

/** ruveqalabs.com: one calm screen. Headline, one card with the form, nothing else. */
export default async function WaitlistPage() {
  const saved = (await cookies()).get(THEME_COOKIE)?.value;
  const theme = saved ? parseTheme(saved) : "light"; // site default; matches the before-paint script
  const logo = { width: 124, height: Math.round((124 * 150) / 676) };

  return (
    <>
      <LogoIntro />
      <SiteMotion />
      <div className="rq-stage relative isolate flex min-h-dvh flex-col overflow-hidden bg-canvas text-fg-primary">
        <Backdrop />

        <header data-anim="header" className="relative flex h-16 items-center justify-between px-5 md:h-20 md:justify-center">
          <Image src={logoDark} alt="Ruveqalabs" {...logo} priority unoptimized className="hidden dark:block" />
          <Image src={logoLight} alt="Ruveqalabs" {...logo} priority unoptimized className="block dark:hidden" />
          <div className="md:absolute md:right-8">
            <ThemeSwitch initial={theme} />
          </div>
        </header>

        <main className="flex flex-1 flex-col items-center px-5 pt-8 pb-16 text-center md:pt-14">
          <span
            data-anim="pill"
            className="inline-flex h-8 items-center gap-2 rounded-full border border-subtle bg-surface/80 py-1 pr-3.5 pl-1 type-caption text-fg-secondary shadow-toast backdrop-blur"
          >
            <span className="flex h-6 items-center rounded-full bg-linear-135 from-brand-from to-brand-to px-2 type-caption font-semibold text-fg-on-brand">Beta</span>
            Ruveqalabs is opening to its first plants
          </span>

          <h1
            data-anim="title"
            className="mt-6 max-w-[760px] font-display text-[clamp(38px,6vw,64px)] leading-[1.04] font-semibold tracking-[-0.035em] text-balance"
          >
            <span data-anim-words>Find the root cause</span>{" "}
            <span data-anim-line className="rq-brand-text">before the next shift starts.</span>
          </h1>

          <p data-anim="lede" className="mt-5 max-w-[500px] text-[16px] leading-[25px] text-balance text-fg-secondary md:text-[17px] md:leading-[27px]">
            AI that reads your MES data and drafts the 8D, every claim tied to its record. Your engineers make the call.
          </p>

          <section
            data-anim="card"
            aria-labelledby="rq-join"
            className="rq-card relative mt-10 w-full max-w-[460px] rounded-overlay border border-subtle p-5 text-left md:mt-12 md:p-6"
          >
            <div className="rq-card-light" />
            <div className="relative flex flex-col gap-5">
              <div className="flex items-center gap-3">
                <div className="flex -space-x-2" aria-hidden>
                  {PILLARS.map(({ Icon, label }) => (
                    <span key={label} className="flex size-8 items-center justify-center rounded-full border-2 border-surface bg-linear-135 from-brand-from to-brand-to text-fg-on-brand">
                      <Icon size={15} strokeWidth={1.5} />
                    </span>
                  ))}
                </div>
                <p className="type-caption text-fg-muted sm:hidden">For quality teams on MES data</p>
                <ul className="hidden flex-wrap gap-x-2 type-caption text-fg-muted sm:flex">
                  {PILLARS.map(({ label }, i) => (
                    <li key={label}>
                      {label}
                      {i < PILLARS.length - 1 && <span aria-hidden className="pl-2">·</span>}
                    </li>
                  ))}
                </ul>
              </div>
              <div className="flex flex-col gap-1">
                <h2 id="rq-join" className="type-title-2 text-fg-primary">
                  Join the waitlist
                </h2>
                <p className="type-body-sm text-fg-secondary">Be one of the first plants to run Ruveqalabs.</p>
              </div>
              <WaitlistForm />
            </div>
          </section>
        </main>

        <footer data-anim="footer" className="flex flex-col items-center justify-center gap-x-3 gap-y-1 sm:flex-row px-5 pb-6 type-caption text-fg-muted">
          <span>© 2026 Ruveqalabs</span>
          <span aria-hidden className="hidden sm:inline">·</span>
          <span>We store only your email and role</span>
        </footer>
      </div>
    </>
  );
}
