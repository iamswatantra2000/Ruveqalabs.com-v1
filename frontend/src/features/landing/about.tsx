import {
  ChartLineUp,
  Compass,
  Eye,
  Files,
  FlowArrow,
  HandPalm,
  LockKey,
  MagnifyingGlass,
  Plant,
  Ruler,
  Scales,
  Timer,
} from "@phosphor-icons/react/ssr";
import Image from "next/image";

import { ROLES, STEPS } from "./content";
import { Arrow, Glyph, Go, SectionTag } from "./parts";

/** About: a high-level introduction to Ruveqalabs. Same building blocks as the landing page.
 *  Facts only: what it does, why, how it behaves, and where it is going (no dates promised). */

const PROBLEMS = [
  {
    Icon: Files,
    title: "The evidence is in five places",
    body: "MES exports, inspection sheets, tool logs, past 8Ds and someone's memory. Every investigation starts by stitching them together by hand.",
  },
  {
    Icon: Timer,
    title: "Root cause takes days",
    body: "Engineers spend days in spreadsheets to answer which parts, which shift, what changed, while suspect parts keep moving.",
  },
  {
    Icon: Scales,
    title: "8Ds are written to close, not to learn",
    body: "Under customer pressure the 8D gets written for the deadline. The same defect comes back because nobody can find what was learned last time.",
  },
];

const BELIEFS = [
  { Icon: MagnifyingGlass, title: "Evidence before opinion", body: "Every claim links to the record it came from. No source, no claim." },
  { Icon: Ruler, title: "Math by code, words by AI", body: "Counts, ranges and statistics are computed, never guessed. The AI writes; it doesn't calculate." },
  { Icon: HandPalm, title: "People decide", body: "AI drafts. An engineer edits, accepts and signs. Every change is logged.", tone: "ai" as const },
  { Icon: LockKey, title: "Read-only by design", body: "We read your MES and never write to it. Your data is never used to train models." },
];

const ROADMAP = [
  {
    stage: "Now",
    Icon: Plant,
    title: "Quality intelligence",
    body: "NCRs and 8D reports for pilot plants, with Traceability Q&A in preview.",
  },
  {
    stage: "Next",
    Icon: ChartLineUp,
    title: "The full Quality suite",
    body: "SPC drift warnings, the supplier scoreboard, the PFMEA gap finder, downtime and OEE, AI shift handover.",
  },
  {
    stage: "Later",
    Icon: FlowArrow,
    title: "Plant-wide intelligence",
    body: "Manufacturing and production intelligence, Vision AI on line cameras, and agentic workflows, all on the same evidence layer.",
    tone: "ai" as const,
  },
];

export function AboutHero() {
  return (
    <section id="top" aria-labelledby="about-title" className="lp-hero relative isolate overflow-hidden">
      <div aria-hidden className="absolute inset-0 -z-10">
        <div data-lp="art" className="absolute inset-0">
          <Image src="/landing/hero-line.jpg" alt="" fill preload sizes="100vw" className="lp-duotone object-cover object-[72%_40%]" />
          <div className="lp-tint absolute inset-0" />
        </div>
        <div className="lp-grid lp-grid-hero absolute inset-0" />
        <div className="lp-hero-veil-left absolute inset-0" />
        <div className="lp-hero-veil-bottom absolute inset-x-0 bottom-0 h-[300px]" />
      </div>
      <div className="lp-container flex flex-col gap-6 pt-[130px] pb-20 lg:pt-[200px] lg:pb-[120px]">
        <div data-lp="rise"><SectionTag>About Ruveqalabs</SectionTag></div>
        <h1 id="about-title" data-lp="title" className="lp-h1 max-w-[900px] text-fg-primary">
          <span data-lp-words>Solve every defect</span>{" "}
          <span data-lp-line className="lp-gradient-text inline-block">once.</span>
        </h1>
        <p data-lp="rise" className="lp-lead max-w-[640px] text-fg-secondary">
          Ruveqalabs is the AI quality analyst for automotive and engineering suppliers. It reads the data your plant
          already has, finds the root cause with the evidence attached, and drafts the 8D for your engineers to sign.
        </p>
        <div data-lp="rise" className="flex flex-col gap-3 sm:flex-row">
          <Go href="/#book" data-magnetic className="lp-btn lp-btn-primary rq-shine">
            Book a demo <Arrow />
          </Go>
          <Go href="/#products" className="lp-btn lp-glass lp-btn-glass">
            See the products
          </Go>
        </div>
      </div>
    </section>
  );
}

export function AboutProblem() {
  return (
    <section aria-labelledby="problem-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <div data-lp="rise" className="flex max-w-[760px] flex-col gap-[18px]">
          <SectionTag>Why we exist</SectionTag>
          <h2 id="problem-title" className="lp-h2 text-balance text-fg-primary">Quality teams have the data. They don&apos;t have the time.</h2>
          <p className="lp-lead text-fg-secondary">
            When a customer complaint lands, a quality engineer has hours to contain and days to explain. The answer is
            almost always in the MES. Getting it out is the hard part.
          </p>
        </div>
        <ul className="lp-rail grid gap-4 lg:grid-cols-3 lg:gap-6">
          {PROBLEMS.map(({ Icon, title, body }) => (
            <li key={title} data-lp="rise" className="lp-spot flex flex-col gap-3 rounded-[20px] border border-strong bg-raised p-7">
              <Glyph icon={Icon} size="lg" />
              <h3 className="lp-h4 mt-5 text-fg-primary">{title}</h3>
              <p className="text-body text-fg-secondary">{body}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

export function AboutWhat() {
  return (
    <section aria-labelledby="what-title" className="relative isolate py-14 lg:py-[120px]">
      <div aria-hidden data-speed="0.8" className="lp-glow absolute top-1/4 -right-40 -z-10 size-[620px]" />
      <div className="lp-container grid gap-10 lg:grid-cols-[minmax(0,440px)_minmax(0,1fr)] lg:gap-16">
        <div data-lp="rise" className="flex flex-col gap-[18px]">
          <SectionTag>What it does</SectionTag>
          <h2 id="what-title" className="lp-h2 text-balance text-fg-primary">An analyst that shows its work.</h2>
          <p className="lp-body text-fg-secondary">
            Ruveqalabs sits beside your MES. It starts with the Excel exports you already have, traces every suspect
            part through genealogy, compares good and bad, and finds what changed. Then it writes the 8D, a source on
            every sentence, and waits for your engineer.
          </p>
        </div>
        <ol className="lp-rail flex flex-col gap-3">
          {STEPS.map((s, i) => (
            <li key={s.n} data-lp="rise" className="lp-glass flex items-start gap-5 rounded-2xl p-5">
              <span className={`grid size-10 shrink-0 place-items-center rounded-full font-mono text-[13px] ${i === 3 ? "lp-tile" : "border border-strong bg-sunken text-fg-secondary"}`}>{s.n}</span>
              <div className="flex flex-col gap-1">
                <h3 className="lp-h4 text-fg-primary">{s.title}</h3>
                <p className="text-body text-fg-secondary">{s.body}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

export function AboutBeliefs() {
  return (
    <section aria-labelledby="beliefs-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <div data-lp="rise" className="flex max-w-[760px] flex-col gap-[18px]">
          <SectionTag>How we build</SectionTag>
          <h2 id="beliefs-title" className="lp-h2 text-balance text-fg-primary">Built for plants that answer to auditors and OEMs.</h2>
        </div>
        <ul className="lp-rail grid gap-4 lg:grid-cols-4 lg:gap-6">
          {BELIEFS.map(({ Icon, title, body, tone }) => (
            <li key={title} data-lp="rise" className="lp-spot flex flex-col gap-3 rounded-[20px] border border-strong bg-raised p-7">
              <Glyph icon={Icon} tone={tone} size="lg" />
              <h3 className="lp-h4 mt-5 text-fg-primary">{title}</h3>
              <p className="text-body text-fg-secondary">{body}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

export function AboutRoadmap() {
  return (
    <section aria-labelledby="roadmap-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <div data-lp="rise" className="flex max-w-[720px] flex-col gap-[18px]">
            <SectionTag>Where we&apos;re going</SectionTag>
            <h2 id="roadmap-title" className="lp-h2 text-balance text-fg-primary">Quality first. Then the whole plant.</h2>
          </div>
          <p data-lp="rise" className="lp-body max-w-[360px] text-fg-secondary">We build each step with our pilot plants, and ship it when it holds up on their data.</p>
        </div>
        <ol className="lp-rail grid gap-4 lg:grid-cols-3 lg:gap-6">
          {ROADMAP.map(({ stage, Icon, title, body, tone }, i) => (
            <li key={stage} data-lp="rise" className={`lp-spot relative flex flex-col gap-3 rounded-[20px] border border-strong p-7 ${i === 0 ? "lp-card-ask" : "bg-raised"}`}>
              <div className="flex items-center justify-between">
                <Glyph icon={Icon} tone={tone} size="lg" />
                <span className={`lp-eyebrow rounded-full border px-2.5 py-1 ${i === 0 ? "border-success-border bg-success-bg text-success-fg" : "border-default bg-sunken text-fg-muted"}`}>{stage}</span>
              </div>
              <h3 className="lp-h4 mt-5 text-fg-primary">{title}</h3>
              <p className="text-body text-fg-secondary">{body}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

export function AboutPeople() {
  return (
    <section aria-labelledby="people-title" className="pb-14 lg:pb-[120px]">
      <div className="lp-container">
        <div data-lp="rise" className="lp-card-ask relative isolate grid gap-8 overflow-hidden rounded-3xl border border-strong p-6 sm:p-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:gap-14">
          <div aria-hidden className="lp-glow -bottom-40 -left-32 -z-10 size-[460px]" />
          <div className="flex flex-col gap-4">
            <SectionTag>Who it&apos;s for</SectionTag>
            <h2 id="people-title" className="lp-h3 text-fg-primary">The people who sign the 8D.</h2>
            <p className="text-body text-fg-secondary">
              Quality engineers at automotive and engineering suppliers, and the heads and plant managers who answer to
              OEM customers. Made in India, for plants everywhere.
            </p>
          </div>
          <div className="flex flex-col justify-center gap-5">
            <ul className="flex flex-wrap gap-2">
              {ROLES.map((r) => (
                <li key={r} className="rounded-full border border-strong bg-sunken px-3.5 py-2 text-body-sm text-fg-secondary">{r}</li>
              ))}
            </ul>
            <ul className="flex flex-col gap-2.5">
              {[
                { Icon: Eye, text: "IATF 16949 ready, audit trail on every edit" },
                { Icon: Compass, text: "India region, private cloud or on-prem" },
              ].map(({ Icon, text }) => (
                <li key={text} className="flex items-center gap-3 text-body text-fg-primary">
                  <Glyph icon={Icon} size="sm" />
                  {text}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}

export function AboutCta() {
  return (
    <section aria-labelledby="about-cta" className="pb-14 lg:pb-[120px]">
      <div className="lp-container">
        <div data-lp="rise" className="relative isolate overflow-hidden rounded-[32px] border border-strong">
          <Image src="/landing/cta.jpg" alt="" fill sizes="(min-width: 1248px) 1200px, 100vw" className="-z-10 object-cover" />
          <div className="flex flex-col items-center gap-5 px-6 py-16 text-center lg:py-[96px]">
            <h2 id="about-cta" className="lp-h2 text-fg-primary">See it on your own data.</h2>
            <p className="lp-lead max-w-[560px] text-fg-secondary">A 30-minute call on one of your real NCRs. Read-only, nothing to install.</p>
            <div className="flex flex-col gap-3 sm:flex-row">
              <Go href="/#book" data-magnetic className="lp-btn lp-btn-primary rq-shine">
                Book a demo <Arrow />
              </Go>
              <Go href="/#products" className="lp-btn lp-glass lp-btn-glass">
                See the products
              </Go>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
