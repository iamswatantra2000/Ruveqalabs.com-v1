import type { Metadata } from "next";
import { cookies } from "next/headers";
import Image from "next/image";

import logoDark from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-dark.svg";
import logoLight from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-light.svg";
import { ThemeSwitch } from "@/components/shell/theme-switch";
import { LogoIntro } from "@/features/waitlist/logo-intro";
import { SiteMotion } from "@/features/waitlist/site-motion";
import { SignalField } from "@/features/waitlist/signal-field";
import { WaitlistForm } from "@/features/waitlist/waitlist-form";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

export const metadata: Metadata = {
  title: { absolute: "Ruveqalabs · Join the waitlist" },
  description:
    "Root cause from your MES data, with the evidence attached. Ruveqalabs drafts the 8D; your quality engineer decides.",
};

/** ruveqalabs.com: one screen. Headline, one field, the evidence line. Nothing else. */
export default async function WaitlistPage() {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  const logo = { width: 132, height: Math.round((132 * 150) / 676) };

  return (
    <>
      <LogoIntro />
      <SiteMotion />
      <div className="rq-stage relative isolate flex min-h-dvh flex-col overflow-hidden">
        <div aria-hidden data-anim="aurora" className="rq-aurora">
          <div data-parallax className="absolute inset-0">
            <div className="rq-blob rq-blob-a" />
            <div className="rq-blob rq-blob-b" />
            <div className="rq-blob rq-blob-c" />
          </div>
          <div className="rq-spot" />
          <div className="rq-fade" />
        </div>
        <SignalField />

        <header data-anim="header" className="flex h-16 w-full items-center justify-between px-5 md:h-20 md:px-10">
          <span>
            <Image src={logoDark} alt="Ruveqalabs" {...logo} priority unoptimized className="hidden dark:block" />
            <Image src={logoLight} alt="Ruveqalabs" {...logo} priority unoptimized className="block dark:hidden" />
          </span>
          <ThemeSwitch initial={theme} />
        </header>

        <main className="flex flex-1 flex-col items-center justify-center px-5 pt-6 pb-28 text-center md:pb-36">
          <span
            data-anim="pill"
            className="inline-flex h-7 items-center gap-2 rounded-full border border-default bg-surface/70 px-3 type-caption text-fg-secondary backdrop-blur"
          >
            <span aria-hidden className="size-1.5 rounded-full bg-accent-fg" />
            Private beta
          </span>

          <h1
            data-anim="title"
            className="mt-7 font-display text-[clamp(44px,9.2vw,124px)] leading-[0.94] font-[650] tracking-[-0.045em] text-fg-primary"
          >
            Root cause,
            <br />
            <span className="rq-grad-text">before the next shift.</span>
          </h1>

          <p
            data-anim="lede"
            className="mt-7 max-w-[520px] text-[17px] leading-[26px] text-balance text-fg-secondary md:text-[19px] md:leading-[29px]"
          >
            Ruveqalabs reads your MES data and drafts the 8D, every claim tied to the record behind it.
            Your engineers decide.
          </p>

          <div data-anim="form" className="mt-10 w-full max-w-[480px]">
            <WaitlistForm />
          </div>
        </main>

        <footer
          data-anim="footer"
          className="flex w-full flex-wrap items-center justify-between gap-x-6 gap-y-2 px-5 pb-6 type-caption text-fg-muted md:px-10 md:pb-8"
        >
          <span>© 2026 Ruveqalabs</span>
          <span className="type-label">MES data in · cited evidence · human sign-off</span>
        </footer>
      </div>
    </>
  );
}
