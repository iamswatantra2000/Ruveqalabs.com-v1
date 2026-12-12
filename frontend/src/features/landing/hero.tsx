import { Check } from "lucide-react";
import Image from "next/image";

import { TRUST } from "./content";
import { AiChip, Arrow, Citation, Confidence } from "./parts";
import { WatchButton } from "./video-dialog";

function KpiCard() {
  return (
    <div className="lp-glass flex items-center gap-3 rounded-2xl px-4 py-3">
      <span aria-hidden className="size-2.5 rounded-full bg-danger-solid" />
      <div>
        <p className="lp-kpi text-fg-primary">529</p>
        <p className="text-caption text-fg-muted">parts above 195 kN · <span className="text-danger-fg">Above USL</span></p>
      </div>
    </div>
  );
}

function StatusPill() {
  return (
    <div className="lp-glass inline-flex items-center gap-2 rounded-full px-3.5 py-2.5 text-caption whitespace-nowrap text-fg-primary">
      <span aria-hidden className="size-2 rounded-full bg-success-solid" />
      Engineer approved · 8D sent
    </div>
  );
}

function RootCauseCard() {
  return (
    <div className="lp-glass flex flex-col gap-3 rounded-[18px] px-[18px] py-4 shadow-[var(--shadow-overlay)]">
      <div className="flex items-center justify-between gap-2">
        <AiChip>AI · D4 root cause</AiChip>
        <Confidence level={3} word="High" />
      </div>
      <p className="lp-display-sm text-fg-primary">Die T-42 change raised press force on ST20 from 21:55.</p>
      <div className="flex flex-wrap gap-1.5">
        <Citation>change · T-42</Citation>
        <Citation>MES · ST20</Citation>
      </div>
    </div>
  );
}

/** Hero (Figma 33:3, mobile 42:248). The rendered art carries the brand idea: noise traces
 *  settle into one cobalt line that ends in the root-cause sphere. */
export function Hero() {
  return (
    <section id="top" aria-labelledby="hero-title" className="relative isolate overflow-hidden">
      {/* Desktop art: 1680 wide at 1440, 120 px bleed left (Figma). */}
      <div aria-hidden className="absolute inset-0 -z-10 hidden lg:block">
        <div data-lp="art" className="absolute top-0 -left-[8.333%] h-full w-[116.667%]">
          <Image src="/landing/hero.jpg" alt="" fill preload fetchPriority="high" sizes="117vw" className="object-cover" />
          <span data-lp="sphere" className="lp-sphere-glow" style={{ left: "75.8%", top: "54%" }} />
        </div>
        <div className="lp-hero-veil-left absolute inset-0" />
        <div className="lp-hero-veil-bottom absolute inset-x-0 bottom-0 h-[300px]" />
      </div>
      <div aria-hidden className="lp-glow absolute top-[380px] left-1/2 -z-10 h-[420px] w-[600px] -translate-x-1/2 lg:hidden" />

      <div className="lp-container relative pt-[100px] pb-12 lg:min-h-[980px] lg:pt-[210px] lg:pb-14">
        <div className="flex max-w-[725px] flex-col gap-5 lg:gap-7">
          <a
            href="#product"
            data-lp="rise"
            className="lp-glass inline-flex w-fit items-center gap-2.5 rounded-full py-1.5 pr-3.5 pl-1.5 text-body-sm text-fg-secondary hover:text-fg-primary"
          >
            <span className="lp-tile rounded-full px-2.5 py-1 text-caption">New</span>
            8D Copilot is open for pilot plants
            <Arrow size={12} />
          </a>

          <h1 id="hero-title" data-lp="title" className="lp-h1 text-fg-primary">
            <span data-lp-words>Every defect,</span>
            <br />
            <span data-lp-line className="lp-gradient-text inline-block">traced to the line.</span>
          </h1>

          <p data-lp="rise" className="lp-lead max-w-[620px] text-fg-secondary">
            Ruveqalabs is the AI quality analyst for automotive suppliers. It reads your MES and past 8Ds, finds the
            root cause with evidence, and drafts the 8D for your engineer to sign.
          </p>

          <div id="hero-cta" data-lp="rise" className="flex flex-col gap-3 sm:flex-row">
            <a href="#book" className="lp-btn lp-btn-primary rq-shine">
              Book a demo <Arrow />
            </a>
            <WatchButton />
          </div>
        </div>

        {/* Desktop floating cards (Figma positions on the 1200 grid). */}
        <div className="pointer-events-none absolute inset-0 hidden lg:block" data-lp-float-layer>
          <div data-lp="float" className="lp-drift absolute top-[300px] left-[61.6%]"><KpiCard /></div>
          <div data-lp="float" className="lp-drift lp-drift-2 absolute top-[420px] left-[85.8%]"><StatusPill /></div>
          <div data-lp="float" className="lp-drift lp-drift-3 pointer-events-auto absolute top-[600px] left-[73.3%] w-[340px]"><RootCauseCard /></div>
        </div>

        {/* Mobile visual card (Figma 42:248). */}
        <div className="mt-7 flex flex-col gap-7 lg:hidden">
          <div aria-hidden className="relative h-[280px] overflow-hidden rounded-[20px] border border-default bg-sunken">
            <div data-lp="art" className="absolute top-[-44%] left-[-121%] aspect-[2400/1400] w-[240%]">
              <Image src="/landing/hero.jpg" alt="" fill sizes="240vw" className="object-cover" />
              <span data-lp="sphere" className="lp-sphere-glow" style={{ left: "75.8%", top: "54%" }} />
            </div>
            <div className="absolute top-4 left-4"><KpiCard /></div>
            <div className="absolute right-4 bottom-4"><StatusPill /></div>
          </div>
          <RootCauseCard />
        </div>

        <ul
          data-lp="rise"
          className="lp-glass mt-7 grid grid-cols-1 rounded-2xl py-1 sm:grid-cols-2 lg:absolute lg:inset-x-0 lg:top-[860px] lg:mt-0 lg:grid-cols-4 lg:py-0"
        >
          {TRUST.map((t, i) => (
            <li
              key={t}
              className={`flex h-11 items-center gap-2.5 px-4 text-body text-fg-secondary lg:h-16 lg:justify-center ${i ? "lg:border-l lg:border-subtle" : ""}`}
            >
              <span className="lp-tile grid size-[18px] place-items-center rounded-full">
                <Check aria-hidden size={11} strokeWidth={3} />
              </span>
              {t}
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
