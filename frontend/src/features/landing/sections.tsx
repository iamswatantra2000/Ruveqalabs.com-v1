import { Buildings, LockKey, UploadSimple } from "@phosphor-icons/react/ssr";
import { ArrowUpRight, Check, Plus } from "lucide-react";
import Image from "next/image";

import { AccessForm } from "./access-form";
import { AskDemo } from "./ask-demo";
import { DOCS_LIVE } from "@/lib/docs-live";

import { DOCS, FAQ, FEATURES, FOOTER_COLUMNS, PRODUCTS, ROLES, SOLUTIONS, SOURCES, STEPS } from "./content";
import { Glyph, Go, Logo, SectionTag, StatusTag } from "./parts";
import { ProductTabs } from "./product-tabs";

/** Section header: tag, title, optional lead. Centred or left-aligned with a side note. */
function Header({ tag, id, title, lead, center = false }: { tag: string; id: string; title: string; lead?: string; center?: boolean }) {
  return (
    <div data-lp="rise" className={`flex flex-col gap-[18px] ${center ? "max-w-[960px] items-center text-center" : "max-w-[720px]"}`}>
      <SectionTag>{tag}</SectionTag>
      <h2 id={id} className="lp-h2 text-balance text-fg-primary">{title}</h2>
      {lead ? <p className={`lp-lead text-fg-secondary ${center ? "max-w-[640px]" : ""}`}>{lead}</p> : null}
    </div>
  );
}

/** Products: the interactive showcase, then the whole Quality suite with honest status. */
export function ProductSection() {
  return (
    <section id="products" aria-labelledby="products-title" className="relative isolate py-14 lg:py-[140px]">
      <div aria-hidden data-speed="0.8" className="lp-glow absolute top-[35%] left-1/2 -z-10 h-[600px] w-[min(1100px,160vw)] -translate-x-1/2" />
      <div className="lp-container flex flex-col items-center gap-8 lg:gap-14">
        <Header
          center
          tag="Products"
          id="products-title"
          title="One AI analyst for every quality job."
          lead="Prevent, react and learn on one data layer built from your MES and quality documents."
        />
        <ProductTabs />

        <div className="mt-6 flex w-full flex-col gap-5 lg:mt-10">
          <div data-lp="rise" className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
            <h3 className="lp-h4 text-fg-primary">The Quality suite</h3>
            <p className="text-body-sm text-fg-muted">Seven products, one data layer. We ship them with our pilot plants.</p>
          </div>
          <ul className="lp-rail grid gap-4 lg:grid-cols-4">
            {PRODUCTS.map(({ id, title, body, Icon, status, tone }, i) => (
              <li
                key={id}
                data-lp="rise"
                className={`lp-spot flex flex-col gap-3 rounded-[20px] border border-strong bg-raised p-6 ${i === 0 ? "lp-card-ask lp-rail-wide lg:col-span-2" : ""}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <Glyph icon={Icon} tone={tone} size={i === 0 ? "lg" : "md"} />
                  {status ? <StatusTag status={status} /> : null}
                </div>
                <h4 className={`mt-3 text-fg-primary ${i === 0 ? "lp-h3" : "lp-h4"}`}>{title}</h4>
                <p className="text-body text-fg-secondary">{body}</p>
                {i === 0 ? (
                  <ul className="mt-auto grid gap-2 pt-4 lg:grid-cols-2">
                    {["Suspect range from genealogy", "Good vs bad comparison", "D1 to D8, cited and signed", "Audit trail on every edit"].map((p) => (
                      <li key={p} className="flex items-center gap-2.5 text-body text-fg-primary">
                        <Check aria-hidden size={14} className="text-accent-fg" />
                        {p}
                      </li>
                    ))}
                  </ul>
                ) : null}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

/** How it works: four steps on one rail. */
export function HowSection() {
  return (
    <section id="how" aria-labelledby="how-title" className="relative py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <Header tag="How it works" id="how-title" title="From a defect to a signed 8D." />
          <p data-lp="rise" className="lp-body max-w-[360px] text-fg-secondary">Math by code, words by AI, decisions by people. In that order, every time.</p>
        </div>
        <ol className="lp-rail grid gap-4 lg:grid-cols-4 lg:gap-6">
          {STEPS.map((s, i) => (
            <li key={s.n} data-lp="rise" className="relative flex flex-col gap-3 rounded-[20px] border border-strong bg-raised p-6">
              <div className="flex items-center gap-3">
                <span className={`grid size-10 place-items-center rounded-full font-mono text-[13px] ${i === 3 ? "lp-tile" : "border border-strong bg-sunken text-fg-secondary"}`}>{s.n}</span>
                <span aria-hidden className="h-px flex-1 bg-strong" />
              </div>
              <h3 className="lp-h4 mt-3 text-fg-primary">{s.title}</h3>
              <p className="text-body text-fg-secondary">{s.body}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

/** Solutions: six areas, plus who it is for. */
export function SolutionsSection() {
  return (
    <section id="solutions" aria-labelledby="solutions-title" className="relative isolate py-14 lg:py-[120px]">
      <div aria-hidden data-speed="0.75" className="lp-glow lp-glow-deep absolute top-1/3 -left-40 -z-10 size-[620px]" />
      <div className="lp-container flex flex-col gap-10 lg:gap-14">
        <Header
          tag="Solutions"
          id="solutions-title"
          title="Intelligence for the whole plant, starting with quality."
          lead="The same evidence layer answers quality, manufacturing and production questions, with AI that shows its work."
        />
        <ul className="lp-rail grid gap-4 lg:grid-cols-3 lg:gap-6">
          {SOLUTIONS.map(({ id, title, body, Icon, tone }) => (
            <li key={id} data-lp="rise" className="lp-spot flex flex-col gap-3 rounded-[20px] border border-strong bg-raised p-7">
              <Glyph icon={Icon} tone={tone} size="lg" />
              <h3 className="lp-h4 mt-5 text-fg-primary">{title}</h3>
              <p className="text-body text-fg-secondary">{body}</p>
            </li>
          ))}
        </ul>
        <div data-lp="rise" className="lp-glass flex flex-col gap-3 rounded-2xl px-5 py-4 lg:flex-row lg:items-center lg:gap-6">
          <p className="lp-eyebrow shrink-0 text-fg-muted">Built for</p>
          <ul className="flex flex-wrap gap-2">
            {ROLES.map((r) => (
              <li key={r} className="rounded-full border border-strong bg-sunken px-3 py-1.5 text-body-sm text-fg-secondary">{r}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

const ICONS = { lock: LockKey, building: Buildings, upload: UploadSimple };

/** Why Ruveqalabs + security: the Ask demo, the evidence image, three trust features. */
export function WhySection() {
  return (
    <section id="security" aria-labelledby="why-title" className="relative py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-5 lg:gap-12">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <Header tag="Why Ruveqalabs" id="why-title" title="Built for plants that answer to auditors and OEMs." />
          <p data-lp="rise" className="lp-body max-w-[340px] text-fg-secondary">Evidence before opinion. Math by code, words by AI. People decide.</p>
        </div>

        <div className="mt-3 grid grid-cols-[minmax(0,1fr)] gap-5 lg:mt-0 lg:grid-cols-[minmax(0,756fr)_minmax(0,420fr)] lg:gap-6">
          <div data-lp="rise" className="lp-card-ask lp-spot relative flex flex-col gap-6 rounded-3xl border border-strong p-5 sm:p-8">
            <div aria-hidden className="lp-glow -top-40 -right-20 size-[420px]" />
            <div className="flex flex-col gap-2.5">
              <p className="lp-eyebrow text-accent-fg">Traceability Q&amp;A · example</p>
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

        <ul className="lp-rail grid gap-5 lg:grid-cols-3 lg:gap-6">
          {FEATURES.map((f) => {
            const Icon = ICONS[f.icon];
            return (
              <li key={f.title} data-lp="rise" className="lp-spot flex flex-col gap-3.5 rounded-[20px] border border-strong bg-raised p-7">
                <Glyph icon={Icon} size="lg" />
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

/** Works with your data: the sources Ruveqalabs reads. */
export function SourcesSection() {
  return (
    <section aria-labelledby="sources-title" className="py-[56px] lg:py-[96px]">
      <div className="lp-container">
        <div data-lp="rise" className="lp-card-ask relative isolate grid gap-8 overflow-hidden rounded-3xl border border-strong p-6 sm:p-10 lg:grid-cols-[380px_minmax(0,1fr)] lg:gap-14">
          <div aria-hidden className="lp-glow -right-32 -bottom-40 -z-10 size-[460px]" />
          <div className="flex flex-col gap-4">
            <SectionTag>Works with your data</SectionTag>
            <h2 id="sources-title" className="lp-h3 text-fg-primary">No rip and replace. Start with what you already export.</h2>
            <p className="text-body text-fg-secondary">Read-only from day one. Excel and CSV first, direct connectors when you are ready.</p>
          </div>
          <ul className="grid content-center gap-2.5 grid-cols-2 sm:gap-3">
            {SOURCES.map(({ label, Icon, tone }) => (
              <li key={label} className="lp-glass flex items-center gap-2.5 rounded-2xl px-3 py-3 text-body-sm text-fg-primary sm:gap-3 sm:px-4 sm:py-3.5 sm:text-body">
                <Glyph icon={Icon} tone={tone} size="sm" />
                {label}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

/** Docs: learn the product, quality and MES. */
export function DocsSection() {
  return (
    <section id="docs" aria-labelledby="docs-title" className="py-14 lg:py-[120px]">
      <div className="lp-container flex flex-col gap-10 lg:gap-12">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <Header tag="Docs" id="docs-title" title="Learn the tool, and the craft behind it." />
          {DOCS_LIVE ? (
            <Go data-lp="rise" href="/docs" className="lp-btn lp-glass lp-btn-glass lp-btn-sm w-fit">
              Browse all docs <ArrowUpRight aria-hidden size={14} />
            </Go>
          ) : (
            <span data-lp="rise" className="lp-btn lp-glass lp-btn-glass lp-btn-sm w-fit cursor-default text-fg-muted">
              Docs coming soon
            </span>
          )}
        </div>
        <ul className="lp-rail grid gap-4 lg:grid-cols-5">
          {DOCS.map(({ id, title, body, Icon, href, tone }) => {
            const inner = (
              <>
                <div className="flex items-center justify-between">
                  <Glyph icon={Icon} tone={tone} size="md" />
                  {href ? <ArrowUpRight aria-hidden size={16} className="lp-arrow text-fg-muted" /> : <StatusTag status="Soon" />}
                </div>
                <h3 className="mt-6 text-body font-semibold text-fg-primary">{title}</h3>
                <p className="text-body-sm text-fg-muted">{body}</p>
              </>
            );
            return (
              <li key={id} data-lp="rise">
                {href ? (
                  <Go href={href} className="lp-spot lp-doc flex h-full flex-col gap-1.5 rounded-[20px] border border-strong bg-raised p-5">
                    {inner}
                  </Go>
                ) : (
                  <div className="flex h-full flex-col gap-1.5 rounded-[20px] border border-dashed border-strong p-5 opacity-75">{inner}</div>
                )}
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}

/** FAQ: native <details>, so it works without JS and with every screen reader. */
export function FaqSection() {
  return (
    <section id="faq" aria-labelledby="faq-title" className="py-14 lg:py-[120px]">
      <div className="lp-container grid gap-10 lg:grid-cols-[380px_minmax(0,1fr)] lg:gap-16">
        <div data-lp-pin className="flex flex-col gap-5 lg:self-start">
          <Header tag="Help" id="faq-title" title="Questions plants ask us." />
          <p data-lp="rise" className="text-body text-fg-secondary">
            Something else? <a href="#book" className="font-semibold text-accent-fg underline-offset-4 hover:underline">Talk to us</a> and we will answer on a call.
          </p>
        </div>
        <div data-lp="rise" data-lp-pin-until className="flex flex-col">
          {FAQ.map(({ q, a }, i) => (
            <details key={q} className="lp-faq group border-b border-subtle" open={i === 0}>
              <summary className="flex cursor-pointer list-none items-center justify-between gap-6 py-5 text-left">
                <span className="lp-display-sm text-[18px] leading-7 text-fg-primary">{q}</span>
                <span className="grid size-8 shrink-0 place-items-center rounded-full border border-strong text-fg-secondary transition-transform duration-200 group-open:rotate-45">
                  <Plus aria-hidden size={15} />
                </span>
              </summary>
              <p className="max-w-[680px] pb-6 text-body text-fg-secondary">{a}</p>
            </details>
          ))}
        </div>
      </div>
    </section>
  );
}

/** CTA: the one real action on the page, an early-access request (saved, not a mailto). */
export function CtaSection() {
  return (
    <section id="book" aria-labelledby="cta-title" className="pt-6 pb-14 lg:pt-0 lg:pb-[120px]">
      <div className="lp-container">
        <div data-lp="rise" className="relative isolate overflow-hidden rounded-[32px] border border-strong">
          <Image src="/landing/cta.jpg" alt="" fill sizes="(min-width: 1248px) 1200px, 100vw" className="-z-10 object-cover" />
          <div className="grid items-center gap-10 px-6 py-14 lg:grid-cols-[minmax(0,1fr)_460px] lg:gap-16 lg:px-16 lg:py-[96px]">
            <div className="flex flex-col gap-5">
              <h2 id="cta-title" className="font-display text-[40px] leading-[44px] font-semibold tracking-[-0.03em] text-fg-primary lg:text-[64px] lg:leading-[68px]">
                Solve every defect once.
              </h2>
              <p className="lp-lead max-w-[520px] text-fg-secondary">
                See Ruveqalabs on your own data in a 30-minute call. Start with your Excel exports.
              </p>
              <ul className="flex flex-col gap-2 pt-1">
                {["A demo on one of your real NCRs", "Read-only, nothing to install", "Pilot pricing per plant"].map((p) => (
                  <li key={p} className="flex items-center gap-2.5 text-body text-fg-primary">
                    <Check aria-hidden size={14} className="text-accent-fg" />
                    {p}
                  </li>
                ))}
              </ul>
            </div>
            <div className="lp-glass-solid flex flex-col gap-5 rounded-overlay p-5 text-left md:p-6">
              <div className="flex flex-col gap-1">
                <h3 className="type-title-2 text-fg-primary">Book a demo</h3>
                <p className="type-body-sm text-fg-secondary">Your work email and role. We take it from there.</p>
              </div>
              <AccessForm />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

/** Footer: real links only (sections on this page and live docs). */
export function Footer({ base = "" }: { base?: "" | "/" }) {
  const at = (href: string) => (base && href.startsWith("#") ? `${base}${href}` : href);
  return (
    <footer className="lp-footer relative isolate overflow-hidden border-t border-subtle">
      <div aria-hidden className="lp-glow absolute top-[260px] left-1/2 -z-10 h-[500px] w-[min(1200px,140vw)] -translate-x-1/2" />
      <div className="lp-container flex flex-col gap-10 pt-14 lg:pt-20">
        <div className="flex flex-col gap-10 lg:flex-row lg:justify-between">
          <div className="flex max-w-[340px] flex-col gap-5">
            <Logo width={153} />
            <p className="text-body text-fg-secondary">
              The AI quality analyst for automotive and engineering suppliers. Every answer, traced to the line.
            </p>
            <Go href={at("#book")} className="lp-btn lp-btn-primary lp-btn-sm w-fit">Book a demo</Go>
          </div>
          <nav aria-label="Footer" className="grid grid-cols-2 gap-x-6 gap-y-10 lg:grid-cols-[repeat(4,180px)] lg:gap-8">
            {FOOTER_COLUMNS.map((c) => (
              <div key={c.title} className="flex flex-col gap-3.5">
                <p className="text-label text-fg-muted uppercase">{c.title}</p>
                <ul className="flex flex-col gap-3">
                  {c.links.map((l) => (
                    <li key={l.label}>
                      <Go href={at(l.href)} className="text-body-sm text-fg-secondary transition-colors hover:text-fg-primary">{l.label}</Go>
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
            IATF 16949 ready · Read-only by design · We store only your email and role
          </p>
        </div>
        <p aria-hidden data-lp="wordmark" className="lp-wordmark -mb-[0.12em] text-center text-[19vw] lg:text-[232px]">
          Ruveqalabs
        </p>
      </div>
    </footer>
  );
}
