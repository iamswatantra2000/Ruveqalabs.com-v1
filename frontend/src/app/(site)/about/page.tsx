import type { Metadata } from "next";

import { AboutBeliefs, AboutCta, AboutHero, AboutPeople, AboutProblem, AboutRoadmap, AboutWhat } from "@/features/landing/about";
import { LandingMotion } from "@/features/landing/landing-motion";
import { SITE_ONLY } from "@/lib/site-mode";
import { Nav } from "@/features/landing/nav";
import { Footer } from "@/features/landing/sections";

export const metadata: Metadata = {
  title: { absolute: "About Ruveqalabs · AI quality analyst for manufacturing" },
  description:
    "Ruveqalabs reads the data your plant already has, finds the root cause with evidence, and drafts the 8D for your engineers to sign. Why we exist, how we build, where we're going.",
};

/** ruveqalabs.com/about: a high-level introduction. Same shell as the landing page
 *  (nav with base "/", smooth scroll wrappers, footer); dark theme. */
export default function AboutPage() {
  return (
    <div data-theme="dark" className="lp min-h-dvh bg-canvas text-fg-primary">
      <LandingMotion />
      <Nav base="/" appOpen={!SITE_ONLY} />
      <div id="smooth-wrapper">
        <div id="smooth-content" className="bg-canvas">
          <main id="main">
            <AboutHero />
            <AboutProblem />
            <AboutWhat />
            <AboutBeliefs />
            <AboutRoadmap />
            <AboutPeople />
            <AboutCta />
          </main>
          <Footer base="/" />
        </div>
      </div>
    </div>
  );
}
