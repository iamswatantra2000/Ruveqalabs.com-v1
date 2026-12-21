import { ArrowRight, Check, Clock, Minus, PenLine, Plus, X } from "lucide-react";
import Image from "next/image";

import { DemoForm } from "./access-form";
import { ProductConsole } from "./console";
import { BY_HAND, CTA_NEXT, D_STACK, FAQ, FOOTER_COLUMNS, PILLARS, PRODUCTS, SOURCES, STORY, WITH_US } from "./content";
import { AiChip, Citation, Glyph, Go, Logo, SectionTag, SuiteChip } from "./parts";

/* Landing v3 sections, 02 → 09 (Figma 128:416 desktop, 136:521 mobile; handoff-v3.md).
   Sizes: lp-d-l 72/76, lp-d-m 56/60, lp-d-s 40/46 on desktop, scaled down on phones. */

function Header({ tag, id, title, lead, size = "l", center = false }: { tag: string; id: string; title: React.ReactNode; lead?: string; size?: "l" | "m"; center?: boolean }) {
  return (
    <div data-lp="rise" className={`flex flex-col gap-5 ${center ? "mx-auto w-full max-w-[1000px] items-center text-center" : "max-w-[720px]"}`}>
      <SectionTag>{tag}</SectionTag>
      <h2 id={id} className={`text-fg-primary ${size === "l" ? "lp-d-l" : "lp-d-m"}`}>{title}</h2>
      {lead ? <p className={`lp-lead text-pretty text-fg-secondary ${center ? "max-w-[620px]" : ""}`}>{lead}</p> : null}
    </div>
  );
}

// ---- 02 Product console ----------------------------------------------------------------------
export function ProductSection() {
  return (
    <section id="products" aria-labelledby="products-title" className="relative isolate pb-14 lg:pb-[140px]">
      <span aria-hidden className="lp-vline mx-auto block h-24 w-0.5 lg:h-[200px]" />
      <div aria-hidden className="lp-glow absolute top-[55%] left-1/2 -z-10 h-[600px] w-[min(1100px,160vw)] -translate-x-1/2" />
      <div className="lp-container flex flex-col items-center gap-8 pt-6 lg:gap-10 lg:pt-5">
        <Header
          center
          tag="The product"
          id="products-title"
          title="One AI analyst for every quality job."
          lead="Prevent, react and learn on one evidence layer built from your MES and quality documents."
        />
        <ProductConsole />
      </div>
    </section>
  );
}

// ---- 03 Quality suite bento ------------------------------------------------------------------
export function SuiteSection() {
  const pick = (id: string) => {
    const found = PRODUCTS.find((p) => p.id === id);
    if (!found) throw new Error(`Unknown product id: ${id}`);
    return found;
  };
  const [ncr, ask, spc] = [pick("ncr-8d"), pick("trace-qa"), pick("spc-drift")];
  const upcoming = PRODUCTS.filter((p) => p.status === "Roadmap");
  return (
    <section id="suite" aria-labelledby="suite-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <Header
            size="m"
            tag="The Quality suite"
            id="suite-title"
            title={
              <>
                Ship what works.
                <br />
                Shape what&apos;s next.
              </>
            }
          />
          <p data-lp="rise" className="max-w-[380px] text-[17px] leading-[26px] text-fg-secondary">
            Two products are live with pilot plants today. Four more are being designed with them.
          </p>
        </div>

        <div className="grid gap-4 lg:grid-cols-[588fr_596fr]">
          {/* Hero card: NCRs and 8D reports. */}
          <article data-lp="rise" className="lp-suite-hero lp-spot flex flex-col gap-5 rounded-[24px] p-6 lg:p-8">
            <div className="flex items-center justify-between gap-3">
              <span className="hidden sm:contents"><Glyph icon={ncr.Icon} size="lg" /></span>
              <SuiteChip status="Pilot" />
            </div>
            <h3 className="lp-d-s text-fg-primary">{ncr.title}</h3>
            <p className="text-[16px] leading-6 text-fg-secondary lg:text-[17px] lg:leading-[26px]">{ncr.body}</p>
            <ul aria-label="Example 8D progress" className="mt-auto flex flex-col gap-2">
              {D_STACK.map((d, i) => (
                <li
                  key={d.label}
                  className={`flex items-center gap-3 rounded-[14px] border px-4 py-3 text-[14px] leading-5 ${i === 4 ? "hidden lg:flex" : ""} ${
                    d.state === "ai" ? "border-ai-border bg-ai-bg text-fg-primary" : d.state === "next" ? "border-subtle text-fg-muted" : "lp-row text-fg-primary"
                  }`}
                >
                  {d.state === "signed" ? (
                    <Check aria-hidden size={15} strokeWidth={2.5} className="text-accent-fg" />
                  ) : (
                    <span aria-hidden className={`size-[15px] rounded-full border-2 ${d.state === "ai" ? "border-ai-solid" : "border-strong"}`} />
                  )}
                  <span className="flex-1">{d.label}</span>
                  {d.state === "signed" && <span className="font-mono text-[11.5px] text-success-fg">signed</span>}
                  {d.state === "ai" && <AiChip>AI draft</AiChip>}
                  {d.state === "next" && <span className="font-mono text-[11.5px]">next</span>}
                </li>
              ))}
            </ul>
          </article>

          <div className="grid gap-4">
            {/* Traceability Q&A. */}
            <article data-lp="rise" className="lp-suite-card lp-spot grid items-center gap-5 rounded-[24px] p-6 md:grid-cols-[minmax(0,1fr)_272px] lg:p-7">
              <div className="flex flex-col gap-3.5">
                <div className="flex items-center gap-3">
                  <span className="hidden sm:contents"><Glyph icon={ask.Icon} tone="ai" size="md" /></span>
                  <SuiteChip status="Preview" />
                </div>
                <h3 className="font-display text-[22px] leading-[30px] font-semibold tracking-[-0.3px] text-fg-primary lg:text-[24px] lg:leading-8">{ask.title}</h3>
                <p className="text-[14px] leading-[21px] text-fg-secondary">{ask.body}</p>
              </div>
              <div aria-label="Example question and answer" role="group" className="hidden flex-col gap-2.5 md:flex">
                <p className="lp-bubble-q ml-auto max-w-[220px] rounded-[16px] rounded-br-[4px] px-3.5 py-2.5 text-[13px] leading-[18px] text-fg-on-accent">Who ran ST20 last night?</p>
                <div className="flex max-w-[250px] flex-col gap-2 rounded-[16px] rounded-bl-[4px] border border-ai-border bg-ai-bg px-3.5 py-2.5">
                  <p className="text-[13px] leading-[18px] text-fg-primary">Night shift, die T-42. OP29 logged the first defect at 21:55.</p>
                  <Citation>MES · ST20 shift log</Citation>
                </div>
              </div>
            </article>

            {/* SPC drift. */}
            <article data-lp="rise" className="lp-suite-card lp-spot grid items-center gap-5 rounded-[24px] p-6 md:grid-cols-[minmax(0,1fr)_272px] lg:p-7">
              <div className="flex flex-col gap-3.5">
                <div className="flex items-center gap-3">
                  <span className="hidden sm:contents"><Glyph icon={spc.Icon} size="md" /></span>
                  <SuiteChip status="Preview" />
                </div>
                <h3 className="font-display text-[22px] leading-[30px] font-semibold tracking-[-0.3px] text-fg-primary lg:text-[24px] lg:leading-8">{spc.title}</h3>
                <p className="text-[14px] leading-[21px] text-fg-secondary">{spc.body}</p>
              </div>
              <div className="relative">
                <svg viewBox="0 0 272 200" className="h-auto w-full" role="img" aria-label="Example: a measurement creeping up over six loads toward the upper limit">
                  <defs>
                    <linearGradient id="lp-spc-area" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0" style={{ stopColor: "var(--accent-bg)", stopOpacity: 0.35 }} />
                      <stop offset="1" style={{ stopColor: "var(--accent-bg)", stopOpacity: 0 }} />
                    </linearGradient>
                  </defs>
                  <path d="M0 40H272" className="stroke-danger-solid" strokeDasharray="4 4" />
                  <path d="M0 170H272" className="stroke-fg-muted" strokeOpacity="0.5" strokeDasharray="4 4" />
                  <path d="M0 130L24 128L48 134L72 124L96 126L120 116L144 108L168 98L192 86L216 76L240 64L272 56V200H0V130Z" fill="url(#lp-spc-area)" />
                  <path d="M0 130L24 128L48 134L72 124L96 126L120 116L144 108L168 98L192 86L216 76L240 64L272 56" fill="none" className="stroke-accent-fg" strokeWidth="2.5" strokeLinejoin="round" />
                  <circle cx="240" cy="64" r="12" className="fill-warning-solid" fillOpacity="0.2" />
                  <circle cx="240" cy="64" r="6" className="fill-warning-solid" />
                </svg>
                <span className="absolute top-[92px] right-2 inline-flex h-6 items-center gap-1.5 rounded-full border border-warning-border bg-warning-bg pr-2.5 pl-2 text-[12px] font-medium text-warning-fg">
                  <span aria-hidden className="size-1.5 rounded-full bg-warning-solid" /> Creeping up · 6 loads
                </span>
              </div>
            </article>
          </div>
        </div>

        {/* Upcoming apps: on the roadmap, not built yet. No dates, no claims. */}
        <div className="flex flex-col gap-5">
          <div data-lp="rise" className="flex items-center gap-3">
            <span className="font-mono text-[11px] tracking-[0.08em] text-fg-muted uppercase">Coming next</span>
            <span aria-hidden className="h-px flex-1 bg-strong" />
          </div>
          <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {upcoming.map((p) => (
              <li key={p.id} data-lp="rise" className="lp-suite-card lp-spot flex flex-col gap-3.5 rounded-[20px] p-5 lg:p-6">
                <div className="flex items-center justify-between gap-3">
                  <Glyph icon={p.Icon} tone={p.tone === "ai" ? "ai" : "accent"} size="sm" />
                  <span className="inline-flex h-[26px] items-center gap-1.5 rounded-full border border-default pr-2.5 pl-2 font-mono text-[11px] text-fg-muted uppercase">
                    <span aria-hidden className="size-1.5 rounded-full bg-fg-muted" />
                    Coming next
                  </span>
                </div>
                <h3 className="font-display text-[18px] leading-[24px] font-semibold tracking-[-0.2px] text-fg-primary">{p.title}</h3>
                <p className="text-[14px] leading-[21px] text-fg-secondary">{p.body}</p>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

// ---- 04 One NCR, start to finish -------------------------------------------------------------
export function StorySection() {
  return (
    <section id="how" aria-labelledby="how-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-12 lg:gap-16">
        <Header center tag="How it works · Example NCR" id="how-title" title="One NCR, start to finish." lead="BRK-220, minute by minute. Math by code, words by AI, decisions by people." />

        <div className="relative w-full">
          {/* The rail (desktop): runs dot 1 → dot 4; the lit part runs dot 1 → dot 3 (the active
              step), filled by scroll in landing-motion.tsx. Dots sit at 12.5 / 37.5 / 62.5 / 87.5 %. */}
          <div aria-hidden className="absolute inset-x-[12.5%] top-[66px] hidden h-0.5 lg:block">
            <span className="lp-rail-track absolute inset-0" />
            <span data-lp-rail className="lp-rail-fill absolute inset-y-0 left-0 w-2/3 origin-left" />
          </div>
          {/* The rail (phones and tablets): down the left. */}
          <span aria-hidden className="lp-rail-v absolute top-2 bottom-8 left-[7px] w-0.5 lg:hidden" />

          <ol className="relative flex flex-col gap-4 lg:grid lg:grid-cols-4 lg:gap-0">
            {STORY.map((s) => (
              <li key={s.tag} data-lp="rise" data-lp-step className="relative flex gap-4 pl-0 lg:flex-col lg:items-center lg:gap-0">
                <span className={`hidden font-signal text-[36px] leading-10 lg:block ${s.state === "next" ? "text-fg-muted" : "text-fg-primary"}`}>{s.time}</span>
                <span aria-hidden className="relative z-10 grid w-4 shrink-0 place-items-start pt-6 lg:mt-[18px] lg:h-[22px] lg:w-auto lg:place-items-center lg:pt-0">
                  <span className={`lp-node-${s.state} block rounded-full ${s.state === "active" ? "size-[22px] -ml-[3px] lg:ml-0" : "size-4"}`} />
                </span>
                <div className={`lp-story-card flex min-w-0 flex-1 flex-col gap-2.5 rounded-[18px] p-5 lg:mx-4 lg:mt-7 lg:items-center lg:self-stretch lg:text-center ${s.state === "active" ? "border-ai-border" : ""}`}>
                  <div className="flex items-center justify-between gap-2 lg:justify-center">
                    <span className="font-mono text-[11.5px] leading-4 text-fg-muted">{s.tag}</span>
                    <span className={`font-signal text-[20px] leading-6 lg:hidden ${s.state === "next" ? "text-fg-muted" : "text-fg-primary"}`}>{s.time}</span>
                  </div>
                  <h3 className={`font-display text-[20px] leading-7 font-semibold tracking-[-0.4px] lg:whitespace-nowrap ${s.state === "next" ? "text-fg-secondary" : "text-fg-primary"}`}>{s.title}</h3>
                  <p className="text-[13px] leading-[18px] text-fg-secondary">
                    <span className="lg:hidden">{s.mobileBody}</span>
                    <span className="hidden lg:inline">{s.body}</span>
                  </p>
                  {s.tag.startsWith("01") && <Citation>QC · OP29 · 21:55</Citation>}
                  {s.tag.startsWith("02") && <Citation>Genealogy · 3 lots</Citation>}
                  {s.state === "active" && <AiChip>AI draft · needs approval</AiChip>}
                  {s.state === "next" && (
                    <span className="inline-flex items-center gap-1.5 font-mono text-[11.5px] text-fg-muted">
                      <PenLine aria-hidden size={13} /> waiting for engineer
                    </span>
                  )}
                </div>
              </li>
            ))}
          </ol>
        </div>

        <p data-lp="rise" className="text-center text-[14px] leading-5 text-fg-muted">36 minutes from defect to a signed 8D, on the example data.</p>
      </div>
    </section>
  );
}

// ---- 05 Before / with ------------------------------------------------------------------------
export function BeforeWithSection() {
  return (
    <section id="why" aria-labelledby="why-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <Header
          center
          tag="Why it matters"
          id="why-title"
          title={
            <>
              The same 8D.
              <br />
              A different week.
            </>
          }
        />
        <div className="relative grid gap-4 lg:grid-cols-2 lg:gap-6">
          <article data-lp="rise" className="lp-before flex flex-col gap-6 overflow-hidden rounded-[24px] p-6 lg:min-h-[520px] lg:p-8">
            {/* Spreadsheet chaos (desktop and tablet). */}
            <div aria-hidden className="relative -mx-8 -mt-8 hidden h-[240px] overflow-hidden sm:block">
              <div className="lp-sheet absolute inset-0" />
              <span className="lp-sticky absolute top-10 left-[44%] rotate-[4deg] px-3.5 py-2.5 text-[13px] font-medium">Re-run MES report??</span>
              <span className="lp-sticky absolute top-[118px] left-[14%] -rotate-3 px-3.5 py-2.5 text-[13px] font-medium">which die was on ST20?</span>
              <span className="lp-sheet-fade absolute inset-x-0 bottom-0 h-24" />
            </div>
            <p className="font-mono text-[11.5px] tracking-[0.06em] text-fg-muted uppercase">Today, by hand</p>
            <ul className="flex flex-col gap-3.5">
              {BY_HAND.map((t) => (
                <li key={t} className="flex items-center gap-3 text-[16px] leading-6 text-fg-secondary lg:text-[17px]">
                  <X aria-hidden size={16} className="shrink-0 text-fg-muted" /> {t}
                </li>
              ))}
            </ul>
            <div className="mt-auto flex items-baseline gap-3 pt-2">
              <span className="font-signal text-[32px] leading-10 text-fg-muted">Days</span>
              <span className="text-[14px] text-fg-muted">typical wait for a first 8D draft</span>
            </div>
          </article>

          <span aria-hidden className="lp-glass absolute top-1/2 left-1/2 z-10 hidden size-14 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full text-accent-fg lg:grid">
            <ArrowRight size={20} />
          </span>

          <article data-lp="rise" className="lp-with flex flex-col gap-6 overflow-hidden rounded-[24px] p-6 lg:min-h-[520px] lg:p-8">
            <div aria-hidden className="hidden h-[208px] items-center justify-center sm:flex">
              <div className="lp-glass flex w-full max-w-[420px] flex-col gap-3 rounded-[18px] p-5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-[11.5px] text-fg-muted">NCR-MNS-2026-014</span>
                  <span className="inline-flex h-6 items-center gap-1.5 rounded-full border border-success-border bg-success-bg pr-2.5 pl-2 text-[12px] text-success-fg">
                    <span className="size-1.5 rounded-full bg-success-solid" /> 8D signed
                  </span>
                </div>
                <div className="grid grid-cols-8 gap-1">
                  {Array.from({ length: 8 }, (_, i) => (
                    <span key={i} className="h-1 rounded-full bg-accent-bg" />
                  ))}
                </div>
                <p className="font-display text-[16px] leading-6 font-medium text-fg-primary">Die T-42 change raised press force on ST20.</p>
              </div>
            </div>
            <p className="font-mono text-[11.5px] tracking-[0.06em] text-accent-fg uppercase">With Ruveqalabs</p>
            <ul className="flex flex-col gap-3.5">
              {WITH_US.map((t) => (
                <li key={t} className="flex items-center gap-3 text-[16px] leading-6 text-fg-primary lg:text-[17px]">
                  <Check aria-hidden size={16} strokeWidth={2.5} className="shrink-0 text-accent-fg" /> {t}
                </li>
              ))}
            </ul>
            <div className="mt-auto flex flex-wrap items-baseline gap-x-3 gap-y-1 pt-2">
              <span className="lp-gradient-text font-signal text-[32px] leading-10">Minutes</span>
              <span className="text-[14px] text-fg-secondary">pilot target, confirmed with pilot plants before launch</span>
            </div>
          </article>
        </div>
      </div>
    </section>
  );
}

// ---- 06 Works with your data + security ------------------------------------------------------
function Orbit() {
  return (
    <div aria-hidden className="relative size-[760px]">
      <svg viewBox="0 0 760 760" className="absolute inset-0 size-full overflow-visible">
        <defs>
          {SOURCES.map((s, i) => (
            <linearGradient key={s.label} id={`lp-spoke-${i}`} gradientUnits="userSpaceOnUse" x1="380" y1="380" x2={s.end[0]} y2={s.end[1]}>
              <stop offset="0" style={{ stopColor: "var(--accent-fg)", stopOpacity: 0.5 }} />
              <stop offset="1" style={{ stopColor: "var(--accent-fg)", stopOpacity: 0.15 }} />
            </linearGradient>
          ))}
        </defs>
        <circle cx="380" cy="380" r="360" fill="none" className="stroke-fg-primary" strokeOpacity="0.05" />
        <circle cx="380" cy="380" r="260" fill="none" className="stroke-strong" strokeDasharray="2 6" />
        <circle cx="380" cy="380" r="160" fill="none" className="stroke-accent-fg" strokeOpacity="0.25" />
        {SOURCES.map((s, i) => (
          <path key={s.label} d={`M380 380L${s.end[0]} ${s.end[1]}`} stroke={`url(#lp-spoke-${i})`} strokeWidth="1.25" />
        ))}
      </svg>
      <span className="lp-core-glow absolute top-1/2 left-1/2 size-[420px] -translate-1/2 rounded-full" />
      <span className="absolute top-1/2 left-1/2 size-[220px] -translate-1/2 overflow-hidden rounded-full">
        <Image src="/landing/orb.jpg" alt="" fill sizes="220px" className="object-cover" />
      </span>
      <span className="absolute top-[530px] left-1/2 flex -translate-x-1/2 flex-col items-center gap-0.5">
        <span className="text-[14px] font-semibold text-fg-primary">Evidence layer</span>
        <span className="font-mono text-[11.5px] text-accent-fg">read-only</span>
      </span>
      {SOURCES.map((s) => (
        <span key={s.label} className="lp-glass absolute inline-flex items-center gap-2.5 rounded-full py-1.5 pr-4 pl-1.5 text-[14px] whitespace-nowrap text-fg-primary" style={{ left: s.x, top: s.y }}>
          <Glyph icon={s.Icon} tone={s.tone} size="xs" />
          {s.label}
        </span>
      ))}
    </div>
  );
}

export function DataSection() {
  return (
    <section id="security" aria-labelledby="data-title" className="relative overflow-x-clip py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-16 lg:gap-24">
        <div className="relative flex flex-col items-center gap-10 xl:min-h-[760px] xl:flex-row xl:items-start">
          <div className="flex w-full flex-col gap-5 xl:w-[420px] xl:pt-40">
            <Header size="m" tag="Works with your data" id="data-title" title="No rip and replace. Start with what you already export." />
            <p data-lp="rise" className="max-w-[460px] text-[17px] leading-[26px] text-fg-secondary">
              Read-only from day one. Excel and CSV first, direct connectors when you are ready. Your MES stays exactly as it is.
            </p>
          </div>
          {/* Full orbit at xl; a small orbit and a list of sources below that. */}
          <div data-lp="rise" className="absolute top-0 left-[560px] hidden xl:block">
            <Orbit />
          </div>
          <div className="flex w-full flex-col items-center gap-6 xl:hidden">
            <div aria-hidden className="relative grid size-[280px] place-items-center">
              <span className="absolute inset-0 rounded-full border border-subtle" />
              <span className="lp-ring-dotted absolute inset-[45px] rounded-full" />
              <span className="lp-core-glow absolute inset-0 rounded-full" />
              <span className="relative size-[120px] overflow-hidden rounded-full">
                <Image src="/landing/orb.jpg" alt="" fill sizes="120px" className="object-cover" />
              </span>
            </div>
            <ul aria-label="Data sources" className="flex max-w-[640px] flex-wrap justify-center gap-2">
              {SOURCES.map((s) => (
                <li key={s.label} className="lp-glass inline-flex items-center gap-2 rounded-full py-1 pr-3.5 pl-1 text-[13px] text-fg-primary">
                  <Glyph icon={s.Icon} tone={s.tone} size="xs" />
                  {s.short ?? s.label}
                </li>
              ))}
            </ul>
          </div>
          <ul className="sr-only">
            {SOURCES.map((s) => (
              <li key={s.label}>{s.label}</li>
            ))}
          </ul>
        </div>

        <div className="flex flex-col gap-8">
          <div data-lp="rise" className="flex flex-col gap-5">
            <span className="lg:hidden"><SectionTag>Trust</SectionTag></span>
            <h2 className="lp-d-s max-w-[700px] text-balance text-fg-primary">Built for plants that answer to auditors and OEMs.</h2>
          </div>
          <ul className="grid gap-4 md:grid-cols-3">
            {PILLARS.map(({ title, body, Icon }) => (
              <li key={title} data-lp="rise" className="lp-glass lp-spot flex flex-col gap-4 rounded-[22px] p-6 lg:p-7">
                <div className="flex items-center gap-3 lg:flex-col lg:items-start lg:gap-5">
                  <Glyph icon={Icon} size="ml" />
                  <h3 className="font-display text-[20px] leading-7 font-semibold tracking-[-0.3px] text-fg-primary lg:text-[24px] lg:leading-8">{title}</h3>
                </div>
                <p className="text-[14px] leading-[21px] text-fg-secondary">{body}</p>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

// ---- 07 FAQ ----------------------------------------------------------------------------------
/** Native <details>, so it works without JS and with every screen reader. */
export function FaqSection() {
  return (
    <section id="faq" aria-labelledby="faq-title" className="py-14 lg:py-[120px]">
      <div className="lp-container grid gap-10 lg:grid-cols-[380px_minmax(0,720px)] lg:justify-between lg:gap-16">
        <div data-lp-pin className="flex flex-col gap-5 lg:self-start">
          <Header size="m" tag="Help" id="faq-title" title="Questions plants ask us." />
          <p data-lp="rise" className="hidden text-[17px] leading-[26px] text-fg-secondary lg:block">
            Still unsure? We answer on the demo call, with your data on screen.
          </p>
        </div>
        <div data-lp="rise" data-lp-pin-until className="flex flex-col gap-3">
          {FAQ.map(({ q, a }, i) => (
            <details key={q} className="lp-faq lp-faq-card group rounded-[18px] px-5 py-[18px] lg:px-6 lg:py-[22px]" open={i === 0}>
              <summary className="flex cursor-pointer list-none items-center justify-between gap-5 text-left">
                <span className="font-display text-[17px] leading-6 font-medium text-fg-primary lg:text-[20px] lg:leading-7">{q}</span>
                <span className="lp-faq-toggle grid size-[30px] shrink-0 place-items-center rounded-full">
                  <Plus aria-hidden size={15} className="group-open:hidden" />
                  <Minus aria-hidden size={15} className="hidden group-open:block" />
                </span>
              </summary>
              <p className="max-w-[640px] pt-3 text-[15px] leading-[23px] text-fg-secondary">{a}</p>
            </details>
          ))}
        </div>
      </div>
    </section>
  );
}

// ---- 08 CTA ----------------------------------------------------------------------------------
export function CtaSection() {
  return (
    <section id="book" aria-labelledby="cta-title" className="pt-6 pb-14 lg:pt-0 lg:pb-[120px]">
      <div className="lp-container">
        <div data-lp="rise" className="lp-cta relative isolate overflow-hidden rounded-[28px] lg:rounded-[32px]">
          <div aria-hidden className="absolute inset-0 -z-10">
            <div className="absolute inset-y-0 left-[170px] hidden w-[1300px] lg:block">
              <Image src="/landing/cta.jpg" alt="" fill sizes="1300px" className="lp-photo object-cover" />
            </div>
            <div className="lp-cta-feather absolute inset-0" />
          </div>
          <div className="grid items-center gap-8 px-5 py-10 sm:px-8 lg:grid-cols-[minmax(0,1fr)_420px] lg:gap-16 lg:px-16 lg:py-[90px]">
            <div className="flex flex-col gap-5">
              <SectionTag>Book a demo</SectionTag>
              <h2 id="cta-title" className="lp-d-l text-fg-primary">
                <span className="block">Solve every defect</span> <span className="lp-gradient-text">once.</span>
              </h2>
              <p className="max-w-[500px] text-[17px] leading-[26px] text-fg-secondary lg:text-[18px] lg:leading-7">
                See Ruveqalabs on one of your real NCRs in a 30-minute call. Start with your Excel exports.
              </p>
              <ul className="hidden flex-wrap gap-x-6 gap-y-2 pt-1 lg:flex">
                {["Read-only, nothing to install", "Pilot pricing per plant"].map((p) => (
                  <li key={p} className="flex items-center gap-2.5 text-[16px] text-fg-primary">
                    <Check aria-hidden size={15} strokeWidth={2.5} className="text-accent-fg" /> {p}
                  </li>
                ))}
              </ul>
            </div>
            <div className="lp-glass flex flex-col gap-5 rounded-[24px] p-5 sm:p-7">
              <div className="flex flex-col gap-1">
                <h3 className="font-display text-[22px] leading-[30px] font-semibold text-fg-primary lg:text-[24px] lg:leading-8">Book a demo</h3>
                <p className="text-[14px] leading-5 text-fg-secondary">Your work email and role. We take it from there.</p>
              </div>
              <DemoForm />
              <div className="lp-next flex items-start gap-3 rounded-[14px] px-4 py-3">
                <Clock aria-hidden size={16} className="mt-0.5 shrink-0 text-accent-fg" />
                <p className="text-[13px] leading-[19px] text-fg-secondary">
                  <span className="sr-only">What happens next: </span>
                  {CTA_NEXT}
                </p>
              </div>
              <p className="hidden text-[12px] text-fg-muted sm:block">No newsletters. We only email you about your demo.</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

// ---- 09 Footer -------------------------------------------------------------------------------
/** Real links only. `base="/"` on other pages (about) so "#faq" becomes "/#faq". */
export function Footer({ base = "" }: { base?: "" | "/" }) {
  const at = (href: string) => (base && href.startsWith("#") ? `${base}${href}` : href);
  return (
    <footer className="lp-footer relative isolate overflow-hidden border-t border-subtle">
      <div className="lp-container flex flex-col gap-10 pt-14 lg:pt-20">
        <div className="flex flex-col gap-10 lg:flex-row lg:justify-between">
          <div className="flex max-w-[300px] flex-col gap-5">
            <Logo width={140} />
            <p className="text-[14px] leading-[21px] text-fg-secondary">
              The AI quality analyst for automotive and engineering suppliers. Every answer, traced to the line.
            </p>
          </div>
          <nav aria-label="Footer" className="grid grid-cols-2 gap-x-6 gap-y-10 lg:flex lg:gap-[60px]">
            {FOOTER_COLUMNS.map((c) => (
              <div key={c.title} className={`flex-col gap-3.5 lg:w-[200px] ${c.wideOnly ? "hidden lg:flex" : "flex"}`}>
                <p className="font-mono text-[11px] tracking-[0.08em] text-fg-muted uppercase">{c.title}</p>
                <ul className="flex flex-col gap-3">
                  {c.links.map((l) => (
                    <li key={l.label}>
                      <Go href={at(l.href)} className="text-[14px] text-fg-secondary transition-colors hover:text-fg-primary">{l.label}</Go>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
        </div>
        <div className="flex flex-col gap-2.5 border-t border-subtle py-6 lg:flex-row lg:items-center lg:justify-between">
          <p className="text-[12px] text-fg-muted">© 2026 Ruveqalabs. Made in India for plants everywhere.</p>
          <p className="text-[12px] text-fg-secondary">IATF 16949 ready · Read-only by design</p>
        </div>
        <p aria-hidden data-lp="wordmark" className="lp-wordmark -mb-[0.12em] text-center text-[length:min(calc((100vw-48px)/5.35),232px)]">
          Ruveqalabs
        </p>
      </div>
    </footer>
  );
}
