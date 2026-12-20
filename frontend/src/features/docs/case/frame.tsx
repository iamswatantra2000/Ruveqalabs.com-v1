import { Check } from "lucide-react";
import Link from "next/link";

import { buttonClass } from "@/features/docs/components/button-styles";

import { CASE_STEPS, stepHref } from "./steps";

const LINK = "inline-flex min-h-11 items-center rounded-input type-docs-small-strong text-accent-fg hover:underline [[data-density=floor]_&]:min-h-docs-target";

/** One step of the case: where you are, one question, one thing to try, then onwards. */
export function CaseFrame({ index, children }: { index: number; children: React.ReactNode }) {
  const step = CASE_STEPS[index]!;
  const next = CASE_STEPS[index + 1];
  return (
    <div className="mx-auto flex w-full max-w-[1000px] flex-col">
      <nav aria-label="Steps of the case" className="pb-10">
        <ol className="flex items-center justify-center gap-2 sm:gap-4">
          {CASE_STEPS.map((s, i) => {
            const on = i === index;
            const before = i < index;
            return (
              <li key={s.slug} className="flex items-center gap-2 sm:gap-4">
                {i > 0 && <span aria-hidden className="h-px w-3 bg-default lg:w-8" />}
                <Link href={stepHref(s.slug)} aria-current={on ? "step" : undefined} className="group flex min-h-11 items-center gap-2 rounded-input">
                  <span
                    className={`flex size-7 items-center justify-center rounded-full border type-docs-caption ${
                      on ? "border-accent-bg bg-accent-bg text-fg-on-accent" : before ? "border-accent-subtle bg-accent-subtle text-accent-fg" : "border-default text-fg-secondary"
                    }`}
                  >
                    {before ? <Check aria-hidden size={14} strokeWidth={2} /> : i + 1}
                  </span>
                  <span className={`max-sm:sr-only ${on ? "type-docs-small-strong text-fg-primary" : "type-docs-small text-fg-secondary group-hover:text-fg-primary"}`}>{s.name}</span>
                </Link>
              </li>
            );
          })}
        </ol>
      </nav>

      <header className="flex flex-col items-center gap-4 pb-10 text-center">
        <h1 className="type-docs-question text-fg-primary">{step.question}</h1>
        <p className="max-w-[720px] type-docs-lead text-balance text-fg-secondary">{step.lead}</p>
      </header>

      <section aria-label="Try it" className="flex flex-col gap-6 rounded-2xl border border-subtle p-5 sm:px-10 sm:py-8">
        {children}
      </section>

      <div className="flex flex-wrap items-center justify-between gap-x-8 gap-y-4 pt-8">
        <div className="flex flex-wrap gap-x-8">
          {step.doIt && (
            <Link href={step.doIt} className={LINK}>
              Do this in Ruveqalabs
            </Link>
          )}
          <Link href={step.learn} className={LINK}>
            Learn the idea
          </Link>
        </div>
        <Link href={next ? stepHref(next.slug) : "/docs/guides"} className={buttonClass("primary")}>
          {next ? `Next: ${next.question[0]!.toLowerCase()}${next.question.slice(1)}` : "See all guides"}
        </Link>
      </div>
    </div>
  );
}
