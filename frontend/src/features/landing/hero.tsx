import { Check } from "lucide-react";
import Image from "next/image";

import { TRUST } from "./content";
import { AiChip, Arrow, Citation, Confidence } from "./parts";
import { WatchButton } from "./video-dialog";

/* Photos (licences in design-squad/ruveqalabs-landing/image-credits.md):
   - hero-line.jpg: robot assembly line, Clemenspool, CC0 (Wikimedia Commons).
   - hero-mill.jpg: CNC cutter on a part, Senior Airman David Owsianka, U.S. Air Force, public domain. */

function KpiCard() {
  return (
    <div className="lp-glass flex items-center gap-3 rounded-2xl px-4 py-3">
      <span aria-hidden className="size-2.5 rounded-full bg-danger-solid" />
      <div>
        <p className="lp-kpi text-fg-primary">
          <span data-lp-count="529">529</span>
        </p>
        <p className="text-caption text-fg-muted">parts above 195 kN · <span className="text-danger-fg">Above USL</span></p>
      </div>
    </div>
  );
}

function StatusPill() {
  return (
    <div className="lp-glass inline-flex items-center gap-2 rounded-full px-3.5 py-2.5 text-caption whitespace-nowrap text-fg-primary">
      <span className="grid size-4 place-items-center rounded-full bg-success-bg text-success-fg">
        <Check aria-hidden size={10} strokeWidth={3} />
      </span>
      Engineer approved · 8D sent
    </div>
  );
}

function RootCauseCard() {
  return (
    <div className="lp-glass-solid flex flex-col gap-3 rounded-[18px] px-[18px] py-4 shadow-[var(--shadow-overlay)]">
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

/** The vision window: a real line photo, a scan beam, a detection box and a HUD.
 *  GSAP plays scan → detect → trace (landing-motion.tsx); without JS it shows the end state. */
function VisionCard() {
  return (
    <div className="lp-glass-solid flex flex-col gap-3 rounded-[22px] p-3 shadow-[var(--shadow-overlay)]">
      <div className="flex items-center gap-2 px-1.5 pt-0.5">
        <span aria-hidden className="flex gap-1.5">
          {[0, 1, 2].map((i) => (
            <span key={i} className="size-2 rounded-full bg-strong" />
          ))}
        </span>
        <span className="min-w-0 truncate font-mono text-[11.5px] text-fg-muted">Vision · Line 3 · ST20 · cam 2</span>
        <span className="flex-1" />
        <span className="inline-flex items-center gap-1.5 font-mono text-[11px] text-fg-secondary">
          <span aria-hidden className="lp-rec size-1.5 rounded-full bg-danger-solid" />
          LIVE
        </span>
      </div>
      <div className="relative aspect-[4/3] overflow-hidden rounded-[14px] border border-subtle bg-sunken">
        <div data-depth="-6" className="absolute -inset-3">
          <Image
            src="/landing/hero-mill.jpg"
            alt="A cutter machining a metal part on the line, seen by the station camera"
            fill
            sizes="(min-width: 1024px) 500px, 100vw"
            className="lp-photo object-cover"
          />
        </div>
        <div aria-hidden className="lp-grid absolute inset-0" />
        <div aria-hidden data-lp-scan className="lp-scan" />

        {/* Detection: brackets + label, on the part edge under the cutter. */}
        <div aria-hidden data-lp-box className="lp-box absolute top-[56%] left-[6%] h-[26%] w-[44%]">
          <span className="lp-bracket top-0 left-0 border-t-2 border-l-2" />
          <span className="lp-bracket top-0 right-0 border-t-2 border-r-2" />
          <span className="lp-bracket bottom-0 left-0 border-b-2 border-l-2" />
          <span className="lp-bracket right-0 bottom-0 border-r-2 border-b-2" />
          <span className="lp-box-dot absolute top-1/2 left-1/2 size-2 -translate-1/2 rounded-full bg-danger-solid" />
        </div>
        <div data-lp-tag className="absolute top-[45%] left-[6%] inline-flex h-6 items-center gap-1.5 rounded-full border border-danger-border bg-danger-bg pr-2.5 pl-2 font-mono text-[11px] whitespace-nowrap text-danger-fg">
          <span aria-hidden className="size-1.5 rounded-full bg-danger-solid" />
          <span data-lp-scramble>Edge defect · part 0417</span>
        </div>

        {/* HUD. */}
        <span aria-hidden className="lp-hud-corner top-2.5 left-2.5 border-t border-l" />
        <span aria-hidden className="lp-hud-corner top-2.5 right-2.5 border-t border-r" />
        <span aria-hidden className="lp-hud-corner bottom-2.5 left-2.5 border-b border-l" />
        <span aria-hidden className="lp-hud-corner right-2.5 bottom-2.5 border-r border-b" />
        <span aria-hidden className="lp-hud-text absolute bottom-3.5 left-4 font-mono text-[10.5px]">20 NOV · 21:58:04 · BRK-220</span>
        <span aria-hidden className="lp-hud-text absolute right-4 bottom-3.5 font-mono text-[10.5px]">
          frame <span data-lp-frames>0417</span>
        </span>
      </div>
    </div>
  );
}

/** Hero: a real production line in the background (duotone, Signal tints), and in front the
 *  whole product idea in one moving picture: the camera scans a part, finds a defect, the line
 *  traces it to its root cause, the engineer signs. Text, CTAs and trust strip are unchanged. */
export function Hero() {
  return (
    <section id="top" aria-labelledby="hero-title" className="lp-hero relative isolate overflow-hidden">
      {/* Background photo: full bleed, duotone, grid, veils. */}
      <div aria-hidden className="absolute inset-0 -z-10">
        <div data-lp="art" className="absolute inset-0">
          <div data-depth="10" className="absolute -inset-6">
            <Image src="/landing/hero-line.jpg" alt="" fill preload fetchPriority="high" sizes="100vw" className="lp-duotone object-cover object-[72%_40%]" />
            <div className="lp-tint absolute inset-0" />
          </div>
        </div>
        <div className="lp-grid lp-grid-hero absolute inset-0" />
        <div className="lp-hero-veil-left absolute inset-0" />
        <div className="lp-hero-veil-bottom absolute inset-x-0 bottom-0 h-[340px]" />
        <div className="lp-glow absolute top-[38%] right-[8%] h-[520px] w-[620px]" />
      </div>

      <div className="lp-container relative pt-[100px] pb-12 lg:pt-[150px] lg:pb-14 xl:min-h-[1000px] xl:pt-[190px]">
        <div className="relative z-10 flex max-w-[725px] flex-col gap-5 lg:gap-7">
          <a
            href="#products"
            data-lp="rise"
            className="lp-glass inline-flex w-fit items-center gap-2.5 rounded-full py-1.5 pr-3.5 pl-1.5 text-body-sm text-fg-secondary hover:text-fg-primary"
          >
            <span className="lp-tile rounded-full px-2.5 py-1 text-caption">New</span>
            NCRs and 8D reports are open for pilot plants
            <Arrow size={12} />
          </a>

          <h1 id="hero-title" data-lp="title" className="lp-h1 text-fg-primary">
            <span data-lp-words>Every defect,</span>
            <br />
            <span data-lp-line className="lp-gradient-text relative inline-block">
              traced to the line.
              <svg aria-hidden viewBox="0 0 600 24" preserveAspectRatio="none" className="lp-underline absolute -bottom-[0.12em] left-0 h-[0.16em] w-full">
                <path data-lp-underline d="M2 16 C 120 4, 260 22, 380 12 S 560 6, 598 10" fill="none" strokeWidth="3" strokeLinecap="round" />
              </svg>
            </span>
          </h1>

          <p data-lp="rise" className="lp-lead max-w-[560px] text-fg-secondary">
            Ruveqalabs is the AI quality analyst for automotive suppliers. It reads your MES and past 8Ds, finds the
            root cause with evidence, and drafts the 8D for your engineer to sign.
          </p>

          <div id="hero-cta" data-lp="rise" className="flex flex-col gap-3 sm:flex-row">
            <a href="#book" data-magnetic className="lp-btn lp-btn-primary rq-shine">
              Book a demo <Arrow />
            </a>
            <WatchButton />
          </div>

          {/* The story in four words, lit one by one as the vision window plays. */}
          <ol data-lp="rise" aria-label="How a defect is handled" className="hidden items-center gap-2 xl:flex">
            {["Scan", "Detect", "Trace", "Sign"].map((s, i) => (
              <li key={s} data-lp-step={i} data-on className="lp-step flex items-center gap-2 font-mono text-[11.5px] tracking-[0.06em] uppercase">
                <span className="lp-step-dot size-1.5 rounded-full" />
                {s}
                {i < 3 ? <span aria-hidden className="lp-step-bar h-px w-8" /> : null}
              </li>
            ))}
          </ol>
        </div>

        {/* Desktop stage: vision window with the cards around it and the trace line. */}
        <div data-lp-stage className="absolute top-[280px] right-0 hidden w-[480px] xl:block 2xl:top-[260px] 2xl:w-[520px]">
          <div data-lp="float" className="relative">
            <div data-depth="-14" className="lp-tilt">
              <VisionCard />
            </div>
          </div>
          <svg aria-hidden viewBox="0 0 520 260" className="lp-trace pointer-events-none absolute top-[300px] -left-[150px] h-[260px] w-[520px] overflow-visible">
            <path data-lp-trace d="M290 62 C 290 120, 200 105, 190 164" fill="none" strokeWidth="1.5" />
            <circle data-lp-trace-dot cx="0" cy="0" r="3.5" />
          </svg>
          <div data-lp="float" className="absolute -top-9 -left-24"><div data-depth="-22" className="lp-drift"><KpiCard /></div></div>
          <div data-lp="float" className="absolute -top-12 right-2"><div data-depth="-26" className="lp-drift lp-drift-2"><StatusPill /></div></div>
          <div data-lp="float" className="absolute top-[440px] -left-[230px] w-[340px] 2xl:top-[470px]"><div data-depth="-30" className="lp-drift lp-drift-3"><RootCauseCard /></div></div>
        </div>

        {/* Below 1280: the same story, stacked (no room for two columns). */}
        <div className="mt-8 flex flex-col gap-4 lg:max-w-[620px] xl:hidden">
          <VisionCard />
          <div className="lp-rail lp-rail-phone flex items-stretch gap-3 lg:flex-row">
            <div className="lp-rail-wide flex flex-col justify-center gap-3 lg:w-[260px] lg:shrink-0">
              <KpiCard />
              <StatusPill />
            </div>
            <div className="lp-rail-wide lg:flex-1"><RootCauseCard /></div>
          </div>
        </div>

        <ul
          data-lp="rise"
          className="lp-glass mt-7 grid grid-cols-2 rounded-2xl py-1 lg:grid-cols-4 lg:py-0 xl:absolute xl:inset-x-0 xl:top-[900px] xl:mt-0"
        >
          {TRUST.map((t, i) => (
            <li
              key={t}
              className={`flex min-h-11 items-center gap-2 px-3 py-1 text-body-sm text-fg-secondary sm:gap-2.5 sm:px-4 sm:text-body lg:h-16 lg:justify-center ${i ? "lg:border-l lg:border-subtle" : ""}`}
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
