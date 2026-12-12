import { Building2, FileUp, Lock } from "lucide-react";
import Image from "next/image";

import { BookActions, Newsletter } from "./actions";
import { AskDemo } from "./ask-demo";
import { FEATURES, FOOTER_COLUMNS } from "./content";
import { Logo, SectionTag } from "./parts";
import { ProductTabs } from "./product-tabs";

/** Product (Figma 33:157): centred header + interactive tabs. */
export function ProductSection() {
  return (
    <section id="product" aria-labelledby="product-title" className="relative isolate py-[72px] lg:py-[140px]">
      <div aria-hidden className="lp-glow absolute top-[45%] left-1/2 -z-10 h-[600px] w-[min(1100px,160vw)] -translate-x-1/2" />
      <span id="solutions" className="absolute top-0" aria-hidden />
      <div className="lp-container flex flex-col items-center gap-8 lg:gap-14">
        <div data-lp="rise" className="flex max-w-[960px] flex-col items-center gap-[18px] text-center">
          <SectionTag>Platform</SectionTag>
          <h2 id="product-title" className="lp-h2 text-fg-primary">One AI analyst for every quality job.</h2>
          <p className="lp-lead max-w-[640px] text-fg-secondary">
            Prevent, react and learn on one data layer built from your MES and quality documents.
          </p>
        </div>
        <ProductTabs />
      </div>
    </section>
  );
}

const ICONS = { lock: Lock, building: Building2, upload: FileUp };

/** Why Ruveqalabs (Figma 36:179): bento of the Ask demo, the evidence image and 3 features. */
export function WhySection() {
  return (
    <section id="security" aria-labelledby="why-title" className="relative py-[72px] lg:pt-10 lg:pb-[140px]">
      <span id="how" className="absolute top-0" aria-hidden />
      <div className="lp-container flex flex-col gap-5 lg:gap-12">
        <div data-lp="rise" className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <div className="flex max-w-[700px] flex-col gap-[18px]">
            <SectionTag>Why Ruveqalabs</SectionTag>
            <h2 id="why-title" className="lp-h2 text-balance text-fg-primary">Built for plants that answer to auditors and OEMs.</h2>
          </div>
          <p className="lp-body max-w-[340px] text-fg-secondary">Evidence before opinion. Math by code, words by AI. People decide.</p>
        </div>

        <div className="mt-3 grid grid-cols-[minmax(0,1fr)] gap-5 lg:mt-0 lg:grid-cols-[minmax(0,756fr)_minmax(0,420fr)] lg:gap-6">
          <div data-lp="rise" className="lp-card-ask lp-spot relative flex flex-col gap-6 rounded-3xl border border-strong p-5 sm:p-8">
            <div aria-hidden className="lp-glow -top-40 -right-20 size-[420px]" />
            <div className="flex flex-col gap-2.5">
              <p className="lp-eyebrow text-accent-fg">Ask the MES</p>
              <h3 className="font-display text-[24px] leading-8 font-semibold text-fg-primary">
                Questions in plain words.
                <br />
                Answers with the records.
              </h3>
            </div>
            <AskDemo />
            <p className="text-caption text-fg-muted">Tap a question to try it.</p>
          </div>

          <div data-lp="rise" className="relative min-h-[320px] overflow-hidden rounded-3xl border border-strong lg:min-h-[356px]">
            <Image src="/landing/orb.jpg" alt="" fill sizes="(min-width: 1024px) 420px, 100vw" className="object-cover object-[50%_35%]" />
            <div className="lp-image-fade absolute inset-x-0 bottom-0 h-[60%]" />
            <div className="absolute inset-x-6 bottom-7 flex flex-col gap-2">
              <p className="lp-eyebrow text-accent-fg">Evidence on every line</p>
              <p className="lp-h4 text-fg-primary">Every AI sentence links to the MES record it came from.</p>
            </div>
          </div>
        </div>

        <ul className="grid gap-5 lg:grid-cols-3 lg:gap-6">
          {FEATURES.map((f) => {
            const Icon = ICONS[f.icon];
            return (
              <li key={f.title} data-lp="rise" className="lp-spot flex flex-col gap-3.5 rounded-[20px] border border-strong bg-raised p-7">
                <span className="lp-tile grid size-11 place-items-center rounded-card border border-strong">
                  <Icon aria-hidden size={20} strokeWidth={1.75} />
                </span>
                <h3 className="lp-h4 mt-7 text-fg-primary">{f.title}</h3>
                <p className="text-body text-fg-secondary">{f.body}</p>
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}

/** CTA band (Figma 36:238): the evidence line ends under the primary button. */
export function CtaSection() {
  return (
    <section id="book" aria-labelledby="cta-title" className="pt-6 pb-14 lg:pt-0 lg:pb-[120px]">
      <div className="lp-container">
        <div data-lp="rise" className="relative isolate overflow-hidden rounded-[32px] border border-strong">
          <Image src="/landing/cta.jpg" alt="" fill sizes="(min-width: 1248px) 1200px, 100vw" className="-z-10 object-cover" />
          <div className="flex flex-col items-center gap-5 px-6 pt-14 pb-[132px] text-center lg:gap-6 lg:pt-[96px] lg:pb-[150px]">
            <h2 id="cta-title" className="font-display text-[40px] leading-[44px] font-semibold tracking-[-0.03em] text-fg-primary lg:text-[72px] lg:leading-[76px]">
              Solve every defect once.
            </h2>
            <p className="lp-lead max-w-[560px] text-fg-secondary">
              See 8D Copilot on your own data in a 30-minute call. Start with your Excel exports.
            </p>
            <BookActions />
          </div>
        </div>
      </div>
    </section>
  );
}

/** Footer (Figma 36:249). */
export function Footer() {
  return (
    <footer id="resources" className="lp-footer relative isolate overflow-hidden border-t border-subtle">
      <div aria-hidden className="lp-glow absolute top-[260px] left-1/2 -z-10 h-[500px] w-[min(1200px,140vw)] -translate-x-1/2" />
      <div className="lp-container flex flex-col gap-10 pt-14 lg:pt-20">
        <div className="flex flex-col gap-10 lg:flex-row lg:justify-between">
          <div className="flex max-w-[400px] flex-col gap-5">
            <Logo width={153} />
            <p className="max-w-[360px] text-body text-fg-secondary">
              The AI quality analyst for automotive and engineering suppliers. Every answer, traced to the line.
            </p>
            <div className="flex flex-col gap-2.5">
              <p className="text-label text-fg-muted uppercase">Product notes, once a month</p>
              <Newsletter />
            </div>
            <div className="flex gap-2">
              {["in", "X", "YT"].map((s) => (
                <a key={s} href="#resources" aria-label={{ in: "LinkedIn", X: "X", YT: "YouTube" }[s]} className="lp-glass grid size-9 place-items-center rounded-full text-caption text-fg-secondary hover:text-fg-primary">
                  {s}
                </a>
              ))}
            </div>
          </div>
          <nav aria-label="Footer" className="grid grid-cols-2 gap-x-6 gap-y-10 lg:grid-cols-[repeat(4,132px)] lg:gap-10">
            {FOOTER_COLUMNS.map((c) => (
              <div key={c.title} className="flex flex-col gap-3.5">
                <p className="text-label text-fg-muted uppercase">{c.title}</p>
                <ul className="flex flex-col gap-3.5">
                  {c.links.map((l) => (
                    <li key={l}>
                      <a href="#resources" className="text-body text-fg-secondary transition-colors hover:text-fg-primary">{l}</a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
        </div>
        <div className="flex flex-col gap-2.5 border-t border-subtle py-6 lg:flex-row lg:items-center lg:justify-between">
          <p className="text-caption text-fg-muted">© 2026 Ruveqalabs. Made in India for plants everywhere.</p>
          <p className="flex items-center gap-2 text-caption text-fg-secondary">
            <span aria-hidden className="size-[7px] rounded-full bg-success-solid" />
            IATF 16949 ready · Read-only by design
          </p>
        </div>
        <p aria-hidden data-lp="wordmark" className="lp-wordmark -mb-[0.12em] text-center text-[19vw] lg:text-[232px]">
          Ruveqalabs
        </p>
      </div>
    </footer>
  );
}
