import type { Metadata } from "next";

import { Hero } from "@/features/landing/hero";
import { LandingMotion } from "@/features/landing/landing-motion";
import { LogoIntro } from "@/features/landing/logo-intro";
import { SITE_ONLY } from "@/lib/site-mode";
import { Nav } from "@/features/landing/nav";
import {
  CtaSection,
  DocsSection,
  FaqSection,
  Footer,
  HowSection,
  ProductSection,
  SolutionsSection,
  SourcesSection,
  WhySection,
} from "@/features/landing/sections";

export const metadata: Metadata = {
  title: { absolute: "Ruveqalabs · AI quality analyst for manufacturing" },
  description:
    "Root cause from your MES data, with the evidence attached. Ruveqalabs traces suspect parts and drafts the 8D; your quality engineer decides.",
};

/** ruveqalabs.com, the main page. Dark theme (light version later).
 *  Order: hero → products → how it works → solutions → why and security → your data → docs
 *  → FAQ → book a demo. */
export default function LandingPage() {
  return (
    <div data-theme="dark" className="lp min-h-dvh bg-canvas text-fg-primary">
      <LogoIntro />
      <LandingMotion />
      <Nav appOpen={!SITE_ONLY} />
      {/* ScrollSmoother wrappers (landing-motion.tsx). Fixed things (nav, intro) stay outside. */}
      <div id="smooth-wrapper">
        <div id="smooth-content" className="bg-canvas">
          <main id="main">
            <Hero />
            <ProductSection />
            <HowSection />
            <SolutionsSection />
            <WhySection />
            <SourcesSection />
            <DocsSection />
            <FaqSection />
            <CtaSection />
          </main>
          <Footer />
        </div>
      </div>
    </div>
  );
}
