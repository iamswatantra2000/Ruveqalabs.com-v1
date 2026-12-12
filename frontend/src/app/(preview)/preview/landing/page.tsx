import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { Hero } from "@/features/landing/hero";
import { LandingMotion } from "@/features/landing/landing-motion";
import { Nav } from "@/features/landing/nav";
import { CtaSection, Footer, ProductSection, WhySection } from "@/features/landing/sections";
import { LogoIntro } from "@/features/waitlist/logo-intro";
import { hasSessionCookie } from "@/lib/auth/session";
import "@/styles/landing.css";

export const metadata: Metadata = {
  title: { absolute: "Ruveqalabs · Landing v2 (private preview)" },
  robots: { index: false, follow: false },
};

/** Landing v2, private preview. Renders only in `next dev` (Swatantra's machine): production
 *  builds return 404 here, and the production proxy also sends every non-"/" path to the
 *  waitlist. Built from Figma "Landing v2" (desktop 33:2, mobile 42:247). Dark theme. */
// Before paint: the Signal logo intro plays on every full page load, never under reduced motion.
const BEFORE_PAINT = `try{document.documentElement.dataset.intro=matchMedia("(prefers-reduced-motion: reduce)").matches?"skip":"play"}catch(e){document.documentElement.dataset.intro="skip"}`;

export default async function LandingPreview() {
  if (process.env.NODE_ENV === "production") notFound();
  // "Docs" shows in the nav once signed in (session cookie present; read on the server).
  const signedIn = await hasSessionCookie();

  return (
    <div data-theme="dark" className="lp min-h-dvh bg-canvas text-fg-primary">
      <script dangerouslySetInnerHTML={{ __html: BEFORE_PAINT }} />
      <LogoIntro />
      <LandingMotion />
      <Nav signedIn={signedIn} />
      <main id="main">
        <Hero />
        <ProductSection />
        <WhySection />
        <CtaSection />
      </main>
      <Footer />
    </div>
  );
}
