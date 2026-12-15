/** Shared parts of the 8D flow (Figma page "8D flow · all steps"), matching the Quality
 *  Intelligence screen: one sentence and the step's one primary action on the right, solid
 *  cards over the dotted stage. Works in server and client components. */
import { Check, ChevronRight, CircleAlert, LoaderCircle } from "lucide-react";
import Link from "next/link";
import type { ReactNode, Ref } from "react";

export const btn = {
  primary: "pt-btn pt-btn-primary",
  ghost: "pt-btn pt-btn-ghost",
  primarySm: "pt-btn pt-btn-primary pt-btn-sm",
  ghostSm: "pt-btn pt-btn-ghost pt-btn-sm",
};

export type Crumb = { label: string; href?: string };

const ROOT: Crumb[] = [
  { label: "Quality Intelligence", href: "/quality" },
  { label: "NCRs and 8D", href: "/home" },
];

/** Where this page sits: every 8D page starts from the hub and the 8D home. */
export function Crumbs({ items = [] }: { items?: Crumb[] }) {
  const trail = [...ROOT, ...items];
  return (
    <nav aria-label="Breadcrumb" className="print:hidden">
      <ol className="flex flex-wrap items-center gap-1.5 type-body-sm text-fg-muted">
        {trail.map((c, i) => (
          <li key={c.label} className="flex items-center gap-1.5" aria-current={i === trail.length - 1 ? "page" : undefined}>
            {i > 0 && <ChevronRight aria-hidden size={14} strokeWidth={1.75} />}
            {c.href && i < trail.length - 1 ? (
              <Link href={c.href} transitionTypes={["nav-back"]} className="-mx-1 rounded-[6px] px-1 duration-fast hover:text-fg-primary">
                {c.label}
              </Link>
            ) : (
              <span className="text-fg-secondary">{c.label}</span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}

/** Never wraps: the headline takes the room left and wraps itself; the actions stay right. */
export function FlowHeader({ crumbs = [], eyebrow, lead, rest, headingRef, children }: { crumbs?: Crumb[]; eyebrow: ReactNode; lead: string; rest?: string; headingRef?: Ref<HTMLHeadingElement>; children?: ReactNode }) {
  return (
    <header className="pt-rise flex flex-col gap-3">
      <Crumbs items={crumbs} />
      <div className="flex items-end justify-between gap-8">
        <div className="flex min-w-0 flex-1 flex-col gap-3">
          <p className="pt-eyebrow text-fg-muted">{eyebrow}</p>
          <h1 ref={headingRef} tabIndex={headingRef ? -1 : undefined} className="fl-h1 text-balance text-fg-primary outline-none">
            {lead} {rest && <span className="text-fg-muted">{rest}</span>}
          </h1>
        </div>
        {children && <div className="flex shrink-0 items-center gap-3 print:hidden">{children}</div>}
      </div>
    </header>
  );
}

export type BarStep = { label: string; href?: string; onPick?: () => void };

/** The step bar: a 3 px line per step, a tick when done. `shown` is the step on screen, which
 *  differs from `current` when a person looks back at a finished step. */
export function StepBar({ label, steps, current, shown }: { label: string; steps: BarStep[]; current: number; shown: number }) {
  return (
    <ol aria-label={label} className="pt-rise pt-rise-2 flex gap-4 print:hidden">
      {steps.map((s, i) => {
        const state = i < current ? "done" : i === current ? "now" : "later";
        const inner = (
          <>
            <span aria-hidden className="fl-step-line" data-state={state} />
            <span className="flex items-center gap-2.5">
              <span className="fl-step-dot tnum" data-state={state}>
                {state === "done" ? <Check aria-hidden size={14} strokeWidth={3} /> : i + 1}
              </span>
              <span className={`truncate type-body-sm ${i === shown ? "font-semibold text-fg-primary" : state === "later" ? "text-fg-muted" : "text-fg-secondary"}`}>
                {s.label}
                {state === "done" && <span className="sr-only"> (done)</span>}
              </span>
            </span>
          </>
        );
        const cls = "flex w-full min-h-11 flex-col gap-3 rounded-[6px] text-left";
        return (
          <li key={s.label} className="min-w-0 flex-1" aria-current={i === shown ? "step" : undefined}>
            {s.href ? (
              <Link href={s.href} scroll={false} className={cls}>
                {inner}
              </Link>
            ) : s.onPick ? (
              <button type="button" onClick={s.onPick} className={cls}>
                {inner}
              </button>
            ) : (
              <span className={cls}>{inner}</span>
            )}
          </li>
        );
      })}
    </ol>
  );
}

/** Main column and side column; they stack below 1024 px. */
export function Cols({ children, side }: { children: ReactNode; side: ReactNode }) {
  return (
    <div className="pt-rise pt-rise-3 grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
      <div className="flex min-w-0 flex-col gap-6">{children}</div>
      <div className="flex min-w-0 flex-col gap-6">{side}</div>
    </div>
  );
}

export function Card({ title, children, className = "", ai = false }: { title?: string; children: ReactNode; className?: string; ai?: boolean }) {
  return (
    <section className={`qi-card flex flex-col gap-4 p-7 ${className}`} data-ai={ai ? "" : undefined}>
      {title && <h2 className="fl-h3 text-fg-primary">{title}</h2>}
      {children}
    </section>
  );
}

export function Group({ title, count, children }: { title: string; count?: number; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-4">
      <h2 className="type-label text-fg-muted">
        {title}
        {count !== undefined && <span className="tnum"> · {count}</span>}
      </h2>
      {children}
    </section>
  );
}

const TONES = {
  danger: "border-danger-border bg-danger-bg text-danger-fg",
  warning: "border-warning-border bg-warning-bg text-warning-fg",
  success: "border-success-border bg-success-bg text-success-fg",
  info: "border-info-border bg-info-bg text-info-fg",
  ai: "border-ai-border bg-ai-bg text-ai-fg",
  neutral: "border-default bg-sunken text-fg-secondary",
};
export type Tone = keyof typeof TONES;

export function Tag({ tone = "neutral", dot = false, children }: { tone?: Tone; dot?: boolean; children: ReactNode }) {
  return (
    <span className={`inline-flex h-6 shrink-0 items-center gap-1.5 rounded-full border px-2.5 type-caption font-medium whitespace-nowrap ${TONES[tone]}`}>
      {dot && <span aria-hidden className="size-1.5 rounded-full bg-current" />}
      {children}
    </span>
  );
}

export function Note({ tone, title, children, action }: { tone: Tone; title?: string; children?: ReactNode; action?: ReactNode }) {
  return (
    <div role={tone === "danger" ? "alert" : "status"} className={`flex items-center gap-6 rounded-[14px] border px-5 py-4 type-body-sm ${TONES[tone]}`}>
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        {title && <p className="font-semibold">{title}</p>}
        {children && <div className="break-words">{children}</div>}
      </div>
      {action}
    </div>
  );
}

export function Problem({ text }: { text: string | null }) {
  if (!text) return null;
  return (
    <p role="alert" className={`flex items-start gap-2.5 rounded-[14px] border px-5 py-4 type-body-sm ${TONES.danger}`}>
      <CircleAlert aria-hidden size={18} strokeWidth={1.75} className="shrink-0" />
      {text}
    </p>
  );
}

/** A citation: the plant rows a claim comes from. Neutral, so it never reads as an action. */
export function Source({ children, title }: { children: ReactNode; title?: string }) {
  return (
    <span title={title} className="inline-flex min-h-6 items-center gap-1.5 rounded-[6px] border border-default bg-sunken px-2 type-caption text-fg-secondary">
      <span aria-hidden className="size-1.5 shrink-0 rounded-[2px] bg-accent-fg" />
      {children}
    </span>
  );
}

export function Spin({ on = true }: { on?: boolean }) {
  return on ? <LoaderCircle aria-hidden size={16} className="animate-spin" /> : null;
}

/** Calm full-width message: empty, nothing to do, cannot continue. */
export function Calm({ title, children, action }: { title: string; children: ReactNode; action?: ReactNode }) {
  return (
    <section className="qi-card pt-rise pt-rise-2 flex flex-col items-start gap-3 p-12">
      <h2 className="pt-h2 text-fg-primary">{title}</h2>
      <p className="max-w-2xl type-body text-fg-secondary">{children}</p>
      {action && <div className="mt-3 flex gap-3">{action}</div>}
    </section>
  );
}
