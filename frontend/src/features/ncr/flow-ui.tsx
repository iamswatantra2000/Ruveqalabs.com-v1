/** Shared parts of the 8D flow (Figma page "8D flow · all steps"), matching the Quality
 *  Intelligence screen: one sentence and the step's one primary action on the right, solid
 *  cards over the dotted stage. Works in server and client components. */
import { Check, ChevronRight, CircleAlert, PenLine, type LucideIcon } from "lucide-react";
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

/** Plant data serves every quality tool, so it hangs on the section, not on NCRs. */
export const PLANT_DATA: Crumb[] = [
  { label: "Quality Intelligence", href: "/quality" },
  { label: "Plant data", href: "/imports" },
];

/** Where this page sits: every 8D page starts from the hub and the 8D home. */
export function Crumbs({ items = [], root = ROOT }: { items?: Crumb[]; root?: Crumb[] }) {
  const trail = [...root, ...items];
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
export function FlowHeader({ crumbs = [], root, eyebrow, lead, rest, headingRef, children }: { crumbs?: Crumb[]; root?: Crumb[]; eyebrow: ReactNode; lead: string; rest?: string; headingRef?: Ref<HTMLHeadingElement>; children?: ReactNode }) {
  return (
    <header className="pt-rise flex flex-col gap-3">
      <Crumbs items={crumbs} root={root} />
      <div className="flex items-end justify-between gap-8">
        <div className="flex min-w-0 flex-1 flex-col gap-3">
          <p className="pt-eyebrow text-fg-muted">{eyebrow}</p>
          <h1 ref={headingRef} tabIndex={headingRef ? -1 : undefined} className={`fl-h1 text-fg-primary outline-none ${rest ? "" : "text-balance"}`}>
            {lead} {rest && <span className="inline-block text-fg-muted">{rest}</span>}
          </h1>
        </div>
        {children && <div className="flex shrink-0 items-center gap-3 print:hidden">{children}</div>}
      </div>
    </header>
  );
}

export type BarStep = {
  label: string;
  /** What this step found, or what it is for ("3 of 8 sections"). Shown when the step is open. */
  note: string;
  icon: LucideIcon;
  /** How far the step itself is, 0–1, for the ring. Finished steps are always full. */
  progress?: number;
  href?: string;
  onPick?: () => void;
};

const RING = 2 * Math.PI * 22.5;

/** The step bar (Figma "Step bar · round 2", Island): one capsule, the step on screen open with
 *  its ring and result, the others as icons. `shown` is the step on screen, which differs from
 *  `current` when a person looks back at a finished step. */
export function StepBar({ label, steps, current, shown }: { label: string; steps: BarStep[]; current: number; shown: number }) {
  // Looking back: point at where the work is. Otherwise: at what comes next.
  const back = shown < current;
  const beside = back ? steps[current] : steps[shown + 1];
  return (
    <div className="pt-rise pt-rise-2 fl-island-row print:hidden">
      <ol aria-label={label} className="fl-island">
        {steps.map((s, i) => {
          const state = i < current ? "done" : i === current ? "now" : "later";
          const open = i === shown;
          const Icon = state === "done" ? Check : s.icon;
          const part = state === "done" ? 1 : Math.min(1, Math.max(0, s.progress ?? 0));
          const inner = (
            <>
              <span aria-hidden className="fl-isle-dot">
                <svg className="fl-isle-ring" viewBox="0 0 48 48" fill="none">
                  <circle cx="24" cy="24" r="22.5" className="fl-isle-track" />
                  {part > 0 && <circle cx="24" cy="24" r="22.5" className="fl-isle-part" strokeDasharray={RING} strokeDashoffset={RING * (1 - part)} />}
                </svg>
                <Icon size={20} strokeWidth={state === "done" ? 2.5 : 1.75} />
              </span>
              <span aria-hidden className="fl-isle-more">
                <span className="fl-isle-text">
                  <span className="fl-isle-name">{s.label}</span>
                  <span className="fl-isle-note tnum">{s.note}</span>
                </span>
              </span>
              <span className="sr-only">
                {s.label}
                {state === "done" ? " (done)" : ""}
                {open ? `: ${s.note}` : ""}
              </span>
              {!open && (
                <span aria-hidden className="fl-isle-tip">
                  {s.label}
                </span>
              )}
            </>
          );
          const attrs = { className: "fl-isle", "data-state": state, "data-open": open || undefined };
          return (
            <li key={s.label} aria-current={open ? "step" : undefined}>
              {s.href ? (
                <Link href={s.href} scroll={false} {...attrs}>
                  {inner}
                </Link>
              ) : s.onPick ? (
                <button type="button" onClick={s.onPick} {...attrs}>
                  {inner}
                </button>
              ) : (
                <span {...attrs}>{inner}</span>
              )}
            </li>
          );
        })}
      </ol>
      {beside && (
        <p className="flex flex-col gap-0.5">
          <span className="type-caption text-fg-muted">{back ? "Now" : "Next"}</span>
          <span className="type-body-sm font-medium text-fg-secondary">{beside.label}</span>
        </p>
      )}
    </div>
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

/** A fact a person typed (Figma `Flow/By hand`). Dashed with a pen, so it never reads as a plant
 *  record, which is a solid `Source` with a square. */
export function ByHand({ who }: { who?: string }) {
  return (
    <span className="inline-flex min-h-6 w-fit items-center gap-1.5 rounded-[6px] border border-dashed border-strong px-2 type-caption text-fg-secondary">
      <PenLine aria-hidden size={12} strokeWidth={2} className="shrink-0" />
      Entered by hand{who ? ` · ${who}` : ""}
    </span>
  );
}

export { Spin } from "@/features/portal/loader";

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
