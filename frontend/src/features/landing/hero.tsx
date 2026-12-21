import { TreeStructure } from "@phosphor-icons/react/ssr";
import { Check } from "lucide-react";
import Image from "next/image";

import { ANNOUNCEMENT, TRUST } from "./content";
import { AiChip, Arrow, Citation, Confidence, Glyph } from "./parts";
import { WatchButton } from "./video-dialog";

/* Landing v3 hero (Figma 128:417 desktop, 136:522 mobile): "the evidence line".
   A glowing cobalt line starts at the defect in the camera, branches to the genealogy and the
   AI root cause, and runs down into the product section. Photos: image-credits.md. */

/** 529 parts above the USL, with the press-force sparkline (Figma 129:495). */
function KpiFloat({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`lp-float flex flex-col rounded-[18px] ${compact ? "gap-1 px-[15px] py-[13px]" : "gap-1.5 px-5 py-[18px]"}`}>
      <div className="flex items-center gap-2.5">
        <span aria-hidden className="lp-dot-glow size-2.5 rounded-full bg-danger-solid" />
        <span className={`font-signal text-fg-primary ${compact ? "text-[24px] leading-7" : "text-[36px] leading-10"}`}>529</span>
      </div>
      {compact ? (
        <p className="font-mono text-[11.5px] leading-4 text-danger-fg">above 195 kN USL</p>
      ) : (
        <>
          <p className="text-[13px] leading-[18px] text-fg-secondary">
            parts above 195 kN · <span className="text-danger-fg">Above USL</span>
          </p>
          <svg aria-hidden viewBox="0 0 220 56" className="h-14 w-[220px] overflow-visible">
            <path d="M0 18H220" className="stroke-danger-solid" strokeOpacity="0.7" strokeDasharray="3.93 3.93" />
            <path d="M0 44L20 41L40 45L60 40L80 43L100 38L120 30L135 16L150 12L170 9L190 13L210 8L220 10" fill="none" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="stroke-accent-fg" />
          </svg>
          <p className="font-mono text-[11.5px] leading-4 text-fg-muted">USL 195 kN · ST20 press force</p>
        </>
      )}
    </div>
  );
}

/** Die T-42 → 3 lots → 1,246 parts (Figma 129:506). */
function GenealogyFloat() {
  return (
    <div className="lp-float flex flex-col gap-3 rounded-[18px] px-5 py-[18px]">
      <div className="flex items-center gap-2.5">
        <Glyph icon={TreeStructure} size="xs" />
        <p className="font-display text-[16px] leading-6 font-medium tracking-[-0.1px] text-fg-primary">Genealogy traced</p>
      </div>
      <svg aria-hidden viewBox="0 0 220 64" className="h-16 w-[220px]">
        <g className="stroke-accent-fg" strokeOpacity="0.6" fill="none">
          <path d="M18 32H70" />
          <path d="M70 32C90 32 90 10 110 10H140" />
          <path d="M70 32H140" />
          <path d="M70 32C90 32 90 54 110 54H140" />
        </g>
        <circle cx="12" cy="32" r="6" className="fill-accent-bg" />
        <circle cx="150" cy="10" r="5" className="fill-danger-solid" />
        <circle cx="150" cy="32" r="5" className="fill-danger-solid" />
        <circle cx="150" cy="54" r="5" className="fill-strong" />
      </svg>
      <p className="font-mono text-[11.5px] leading-4 text-fg-secondary">Die T-42 → 3 lots → 1,246 parts</p>
    </div>
  );
}

function ApprovedFloat({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`lp-float inline-flex items-center rounded-full whitespace-nowrap ${compact ? "gap-2 py-2.5 pr-3.5 pl-2.5" : "gap-2.5 py-3 pr-[18px] pl-3"}`}>
      <span className={`grid place-items-center rounded-full bg-success-bg text-success-fg ${compact ? "size-[22px]" : "size-[26px]"}`}>
        <Check aria-hidden size={compact ? 12 : 14} strokeWidth={2.5} />
      </span>
      <span className={`font-semibold text-fg-primary ${compact ? "text-[12px] leading-4" : "text-[14px] leading-5"}`}>
        {compact ? "Approved · 8D sent" : "Engineer approved · 8D sent"}
      </span>
    </div>
  );
}

function RootCauseFloat({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`lp-float lp-float-ai flex flex-col gap-3 rounded-[18px] ${compact ? "p-[17px]" : "p-5"}`}>
      <div className="flex items-center justify-between gap-2">
        <AiChip>AI · D4 root cause</AiChip>
        {compact ? (
          <span aria-label="Confidence high" className="flex gap-[3px]">
            {[0, 1, 2].map((i) => <span key={i} className="h-1 w-3 rounded-[2px] bg-ai-solid" />)}
          </span>
        ) : (
          <Confidence level={3} word="High" />
        )}
      </div>
      <p className={`font-display font-semibold text-fg-primary ${compact ? "text-[17px] leading-6 tracking-[-0.2px]" : "text-[20px] leading-7 tracking-[-0.3px]"}`}>
        Die T-42 change raised press force on ST20 from 21:55.
      </p>
      <div className="flex flex-wrap gap-1.5">
        <Citation>change · T-42</Citation>
        <Citation>{compact ? "MES · 21:55" : "MES · ST20 · 21:55"}</Citation>
      </div>
    </div>
  );
}

/** The station camera: real photo, grid, detection box, the defect dot (where the evidence
 *  line starts) and the scan line, the only thing on the page that keeps moving. */
function VisionWindow({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`lp-float lp-float-strong flex flex-col rounded-[22px] ${compact ? "gap-2.5 p-[11px]" : "gap-3 p-3.5"}`}>
      <div className="flex items-center gap-1.5 px-1.5">
        {!compact &&
          [0, 1, 2].map((i) => <span key={i} aria-hidden className="size-2 rounded-full bg-strong" />)}
        <span className={`min-w-0 truncate font-mono text-[11.5px] leading-4 text-fg-muted ${compact ? "" : "pl-2"}`}>
          {compact ? "Line 3 · ST20 · cam 2" : "Vision · Line 3 · ST20 · cam 2"}
        </span>
        <span className="flex-1" />
        <span className="inline-flex items-center gap-1.5 font-mono text-[11.5px] leading-4 text-fg-secondary">
          <span aria-hidden className="lp-dot-glow size-[7px] rounded-full bg-danger-solid" />
          LIVE
        </span>
      </div>
      <div className={`relative overflow-hidden rounded-[14px] bg-sunken ${compact ? "aspect-[322/220]" : "aspect-[572/340]"}`}>
        <Image
          src="/landing/hero-mill.jpg"
          alt="A cutter machining a metal part on the line, seen by the station camera"
          fill
          sizes="(min-width: 1024px) 572px, 100vw"
          className="lp-photo object-cover"
        />
        <div aria-hidden className="lp-grid lp-grid-cam absolute inset-0" />
        <div aria-hidden className="lp-cam-shade absolute inset-0" />
        <div aria-hidden className="lp-detect absolute top-[51.8%] left-[16.8%] h-[32.4%] w-[29.7%] rounded-[4px]" />
        <span className="absolute top-[41.2%] left-[16.8%] inline-flex items-center gap-1.5 rounded-full border border-danger-fg bg-danger-bg py-1 pr-2.5 pl-2 font-mono text-[11.5px] leading-4 whitespace-nowrap text-danger-fg">
          <span aria-hidden className="size-1.5 rounded-full bg-danger-solid" />
          {compact ? "Edge defect · 0417" : "Edge defect · part 0417"}
        </span>
        <span aria-hidden className="lp-defect absolute top-[66.5%] left-[30.8%] size-2.5 rounded-full bg-danger-solid" />
        <span aria-hidden data-lp-scan className="lp-scanline absolute inset-x-0 top-[35.3%] h-0.5" />
        {!compact && (
          <>
            <span aria-hidden className="absolute bottom-2 left-3.5 font-mono text-[11.5px] leading-4 text-fg-secondary">20 NOV · 21:58:04 · BRK-220</span>
            <span aria-hidden className="absolute right-3.5 bottom-2 font-mono text-[11.5px] leading-4 text-fg-secondary">frame 0417</span>
          </>
        )}
      </div>
    </div>
  );
}

/** Desktop evidence line (Figma 130:451): defect → AI card, defect → genealogy, defect → down. */
function EvidenceLine() {
  return (
    <svg aria-hidden viewBox="0 0 1200 760" className="lp-evidence pointer-events-none absolute top-0 left-0 h-[760px] w-[1200px] overflow-visible">
      <defs>
        <linearGradient id="lp-ev-a" gradientUnits="userSpaceOnUse" x1="496" y1="0" x2="860" y2="0">
          <stop offset="0" style={{ stopColor: "var(--accent-bg)" }} />
          <stop offset="1" style={{ stopColor: "var(--brand-to)", stopOpacity: 0.9 }} />
        </linearGradient>
        <linearGradient id="lp-ev-b" gradientUnits="userSpaceOnUse" x1="282" y1="0" x2="496" y2="0">
          <stop offset="0" style={{ stopColor: "var(--accent-bg)" }} />
          <stop offset="1" style={{ stopColor: "var(--brand-to)", stopOpacity: 0.9 }} />
        </linearGradient>
        <linearGradient id="lp-ev-c" gradientUnits="userSpaceOnUse" x1="0" y1="314" x2="0" y2="760">
          <stop offset="0" style={{ stopColor: "var(--accent-bg)" }} />
          <stop offset="1" style={{ stopColor: "var(--brand-to)", stopOpacity: 0.9 }} />
        </linearGradient>
      </defs>
      <path data-lp-evidence d="M496 314C616 354 740 330 860 340" stroke="url(#lp-ev-a)" />
      <path data-lp-evidence d="M496 314C416 334 400 300 282 350" stroke="url(#lp-ev-b)" />
      <path data-lp-evidence d="M496 314C496 440 600 420 600 540L600 760" stroke="url(#lp-ev-c)" />
    </svg>
  );
}

export function Hero() {
  return (
    <section id="top" aria-labelledby="hero-title" className="lp-hero relative isolate overflow-hidden">
      {/* Background: grayscale factory photo, cobalt → iris tint, veil, 4 % engineering grid. */}
      <div aria-hidden className="absolute inset-0 -z-10">
        <div data-lp="art" className="absolute inset-x-0 top-0 h-[760px] lg:h-[1000px]">
          <Image src="/landing/hero.jpg" alt="" fill preload fetchPriority="high" sizes="100vw" className="lp-hero-photo object-cover" />
          <div className="lp-tint-v3 absolute inset-0" />
        </div>
        <div className="lp-hero-veil3 absolute inset-0" />
        <div className="lp-grid lp-grid-v3 absolute inset-x-0 top-0 h-[760px] lg:h-[1000px]" />
        <div className="lp-stage-glow absolute top-[640px] left-1/2 h-[420px] w-[520px] -translate-x-1/2 lg:top-[600px] lg:h-[520px] lg:w-[1100px]" />
      </div>

      <div className="lp-container relative pt-[96px] pb-14 lg:pt-[150px] lg:pb-24">
        {/* Headline block (Figma 128:526). */}
        <div className="relative z-10 flex flex-col items-center text-center">
          <a
            href="#products"
            data-lp="rise"
            className="lp-glass inline-flex w-fit items-center gap-2.5 rounded-full py-1.5 pr-3.5 pl-1.5 text-[13px] leading-[18px] text-fg-secondary hover:text-fg-primary"
          >
            <span className="lp-new rounded-full px-2.5 py-[3px] text-[12px] leading-4 font-medium tracking-[0.1px] text-fg-primary">New</span>
            <span className="sm:hidden">{ANNOUNCEMENT.short}</span>
            <span className="hidden sm:inline">{ANNOUNCEMENT.long}</span>
            <Arrow size={14} />
          </a>

          <h1 id="hero-title" data-lp="title" className="lp-hero-title mt-[22px] text-fg-primary lg:mt-0">
            <span data-lp-words className="block">Every defect,</span>
            <span data-lp-line className="lp-gradient-text relative inline-block">
              traced to the line.
              <svg aria-hidden viewBox="0 0 640 24" preserveAspectRatio="none" className="lp-underline3 absolute top-[86%] left-[19%] h-[0.21em] w-[57%] overflow-visible">
                <defs>
                  <linearGradient id="lp-ul" x1="0" x2="1" y1="0" y2="0">
                    <stop offset="0" style={{ stopColor: "var(--brand-from)", stopOpacity: 0 }} />
                    <stop offset="0.4" style={{ stopColor: "var(--accent-bg)" }} />
                    <stop offset="1" style={{ stopColor: "var(--brand-to)" }} />
                  </linearGradient>
                </defs>
                <path data-lp-underline d="M4 18C160 4 420 2 636 12" fill="none" stroke="url(#lp-ul)" strokeWidth="3" strokeLinecap="round" />
              </svg>
            </span>
          </h1>

          <p data-lp="rise" className="lp-lead3 mt-[18px] max-w-[680px] text-fg-secondary lg:mt-5">
            <span className="hidden sm:inline">Ruveqalabs is the AI quality analyst for automotive suppliers.</span>
            <span className="sm:hidden">The AI quality analyst for automotive suppliers.</span> It reads your MES and past 8Ds, finds the root cause with
            evidence, and drafts the 8D for your engineer to sign.
          </p>

          <div id="hero-cta" data-lp="rise" className="mt-[26px] flex w-full flex-col gap-2.5 sm:w-auto sm:flex-row sm:gap-3.5 lg:mt-8">
            <a href="#book" data-magnetic className="lp-btn lp-btn-primary lp-btn-lg rq-shine">
              Book a demo <Arrow size={18} />
            </a>
            <WatchButton className="lp-btn-lg" />
          </div>
        </div>

        {/* Desktop evidence stage (Figma 129:451), 1200 × 520; zoomed to 80 % between 1024 and 1279. */}
        <div data-lp-stage className="lp-stage relative mx-auto mt-16 hidden h-[520px] w-[1200px] lg:block">
          <EvidenceLine />
          <div data-lp="float" className="absolute top-10 left-[300px] w-[600px]"><VisionWindow /></div>
          <div data-lp="float" className="absolute top-[60px] left-0 w-[262px]"><KpiFloat /></div>
          <div data-lp="float" className="absolute top-[310px] left-5 w-[262px]"><GenealogyFloat /></div>
          <div data-lp="float" className="absolute top-20 left-[900px]"><ApprovedFloat /></div>
          <div data-lp="float" className="absolute top-[300px] left-[860px] w-[340px]"><RootCauseFloat /></div>
          <span aria-hidden data-lp="float" className="lp-node absolute top-[335px] left-[855px]" />
          <span aria-hidden data-lp="float" className="lp-node absolute top-[345px] left-[277px]" />
        </div>

        {/* Phone and tablet stage (Figma 136:625): the same story, stacked. */}
        <div data-lp-stage-sm className="relative mx-auto mt-12 max-w-[560px] lg:hidden">
          <span aria-hidden className="lp-evline-v absolute top-[60%] left-1/2 -z-10 h-[calc(40%+220px)] w-0.5 -translate-x-1/2" />
          <div className="flex items-start justify-between gap-2 px-1">
            <div data-lp="float"><KpiFloat compact /></div>
            <div data-lp="float" className="pt-2.5"><ApprovedFloat compact /></div>
          </div>
          <div data-lp="float" className="relative mx-3 mt-2"><VisionWindow compact /></div>
          <div data-lp="float" className="relative z-10 -mt-11 ml-auto w-[300px] max-w-[84%]"><RootCauseFloat compact /></div>
        </div>

        {/* Trust strip (Figma 129:569): one glass strip on desktop, a 2 × 2 grid on phones. */}
        <ul data-lp="rise" className="lp-trust relative z-10 mt-12 grid grid-cols-2 gap-2 lg:mt-3 lg:flex lg:h-[38px] lg:items-center lg:justify-between lg:gap-0 lg:rounded-[20px] lg:px-7">
          {TRUST.map(({ label, short, Icon }) => (
            <li key={label} className="lp-trust-item flex h-11 items-center gap-2 rounded-[14px] px-3 text-[13px] leading-[18px] text-fg-primary lg:h-8 lg:gap-3 lg:rounded-none lg:px-0 lg:text-[14px] lg:leading-5">
              <span className="hidden lg:contents"><Glyph icon={Icon} size="xs" /></span>
              <Icon aria-hidden size={16} weight="duotone" className="shrink-0 text-accent-fg lg:hidden" />
              <span className="lg:hidden">{short}</span>
              <span className="hidden lg:inline">{label}</span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
