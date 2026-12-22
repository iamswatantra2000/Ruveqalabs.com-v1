import Link from "next/link";
import type { ReactNode } from "react";

import { stepHref } from "@/features/docs/case/steps";
import { buttonClass } from "@/features/docs/components/button-styles";
import type { DocMeta } from "@/features/docs/content/types";

import { HashWash } from "./doc-chrome";
import { AllGuides } from "./left-nav";
import { Feedback, type PagerLink } from "./parts";

/** "Read an NCR" → "read an NCR"; "NCR list" and "5-Why" stay as they are. */
const midSentence = (t: string) => (/^[A-Z][a-z]/.test(t) ? t[0]!.toLowerCase() + t.slice(1) : t);

/** A short guide (Figma DS3): the answer, one picture, short steps, then folded help. */
export function ShortGuide({ meta, next, feedbackSent, children }: { meta: DocMeta; next?: PagerLink; feedbackSent?: boolean; children: ReactNode }) {
  return (
    <article className="flex w-full max-w-[760px] flex-col">
      <HashWash />
      <div className="hidden pb-2 [[data-density=floor]_&]:block">
        <AllGuides className="" />
      </div>
      <header className="flex flex-col gap-3 pb-8">
        <h1 className="type-docs-h1 text-fg-primary [[data-density=floor]_&]:type-docs-floor-h1">{meta.title}</h1>
        <p className="type-docs-lead text-fg-secondary">{meta.description}</p>
      </header>
      <div className="docs-prose docs-short max-w-none! [&_[data-docs-wash]]:bg-accent-subtle">{children}</div>
      <div className="flex flex-wrap items-center justify-between gap-4 pt-10 pb-12">
        {meta.case ? (
          <Link href={stepHref(meta.case)} className="inline-flex min-h-11 items-center rounded-input type-docs-small-strong text-accent-fg hover:underline">
            See it in the cracked bracket case
          </Link>
        ) : (
          <span />
        )}
        {next && (
          <Link href={next.href} className={buttonClass("secondary")}>
            Next: {midSentence(next.title)}
          </Link>
        )}
      </div>
      <Feedback href={meta.href} forceSent={feedbackSent} />
    </article>
  );
}
