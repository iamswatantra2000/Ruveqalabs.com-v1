import { ArrowRight } from "lucide-react";
import Link from "next/link";

import { Bracket } from "@/features/docs/case/parts";
import { CASE_STEPS, stepHref } from "@/features/docs/case/steps";
import { buttonClass } from "@/features/docs/components/button-styles";
import { BigSearch } from "@/features/docs/search/big-search";

const COMMON = [
  ["Raise an NCR", "/docs/product/raise-an-ncr"],
  ["Block parts at risk", "/docs/product/block-suspect-parts"],
  ["Read an NCR", "/docs/product/read-an-ncr"],
] as const;

const PARTS = 30;
const CHANGE = 12;
const RETURNED = new Set([12, 14, 16, 19]);
const LINK = "inline-flex min-h-11 items-center gap-1.5 rounded-input text-accent-fg hover:underline [[data-density=floor]_&]:min-h-docs-target";

/** Docs home (Figma DS1): one example case to follow, then a quick way to an answer. */
export default function DocsHome() {
  return (
    <div className="mx-auto flex w-full max-w-[1120px] flex-col">
      <header className="flex flex-col items-center gap-5 pt-8 pb-12 text-center lg:pt-12">
        <p className="type-docs-small text-fg-secondary">An example case, with made-up data</p>
        <h1 className="type-docs-display text-balance text-fg-primary">
          14 brackets came back cracked. <span className="text-fg-muted lg:block">See how a quality team solves it.</span>
        </h1>
        <Link href={stepHref(CASE_STEPS[0]!.slug)} className={buttonClass("primary", "mt-3")}>
          Start the case
        </Link>
      </header>

      <div aria-hidden className="flex justify-between pb-10">
        {Array.from({ length: PARTS }, (_, i) => (
          <span key={i} className={`docs-part ${i % 2 ? "max-sm:hidden" : ""}`} style={{ animationDelay: `${i * 18}ms` }}>
            <Bracket kind={i < CHANGE ? "safe" : RETURNED.has(i) ? "returned" : "suspect"} className="w-4 lg:w-[26px]" />
          </span>
        ))}
      </div>

      <ol aria-label="The case in five steps" className="grid gap-y-6 sm:grid-cols-5">
        {CASE_STEPS.map((s, i) => (
          <li key={s.slug}>
            <Link href={stepHref(s.slug)} className="group flex gap-4 rounded-input sm:flex-col">
              <span className="flex items-center">
                <span
                  className={`flex size-9 shrink-0 items-center justify-center rounded-full border type-docs-small-strong transition-colors duration-fast group-hover:border-accent-bg group-hover:text-accent-fg ${
                    i === 0 ? "border-accent-bg bg-accent-subtle text-accent-fg" : "border-default text-fg-secondary"
                  }`}
                >
                  {i + 1}
                </span>
                {i < CASE_STEPS.length - 1 && <span aria-hidden className="hidden h-px flex-1 bg-default sm:block" />}
              </span>
              <span className="flex flex-col gap-0.5 sm:pr-4">
                <span className="type-docs-h4 text-fg-primary">{s.name}</span>
                <span className="type-docs-small text-fg-secondary">{s.question}</span>
              </span>
            </Link>
          </li>
        ))}
      </ol>

      <section aria-labelledby="answer" className="flex flex-col items-center gap-5 pt-20">
        <h2 id="answer" className="type-docs-h4 text-fg-primary">
          Just need an answer?
        </h2>
        <BigSearch />
        <ul className="flex flex-wrap justify-center gap-x-8">
          {COMMON.map(([label, href]) => (
            <li key={href}>
              <Link href={href} className={`${LINK} type-docs-small`}>
                {label}
              </Link>
            </li>
          ))}
          <li>
            <Link href="/docs/guides" className={`${LINK} type-docs-small-strong`}>
              All guides <ArrowRight aria-hidden size={16} strokeWidth={1.5} />
            </Link>
          </li>
        </ul>
      </section>
    </div>
  );
}
