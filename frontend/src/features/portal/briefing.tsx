/** Quality Intelligence · Briefing (design-squad/quality-intelligence-dashboard, Figma frame
 *  4:6): plant pulse, the NCRs that need you, data freshness and the tools row. Real API data
 *  only: no number or AI claim is shown without its source. */
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  DatabaseZap,
  Lock,
} from "lucide-react";
import Link from "next/link";

import { CountUp } from "./count-up";
import { QUALITY, toolState } from "./catalog";
import { ToolIcon } from "./tool-icon";
import {
  ago,
  nextAction,
  urgencyOf,
  type Who,
} from "@/features/ncr/queue";
import type { DataHealth, Me, Ncr, Pulse } from "@/lib/api/types";

const FMT = new Intl.NumberFormat("en-IN");
const plural = (n: number, one: string, many = `${one}s`) =>
  `${FMT.format(n)} ${n === 1 ? one : many}`;

/** The headline: one sentence that answers "is my plant OK?" from the numbers. */
export function headline(mine: number, pulse: Pulse | null): [string, string] {
  if (!pulse)
    return [
      "Your quality picture.",
      "Ask your admin for NCR access to see more.",
    ];
  if (mine > 0) {
    const lead = `${plural(mine, "thing")} need${
      mine === 1 ? "s" : ""
    } you today.`;
    if (pulse.not_contained > 0)
      return [lead, `${plural(pulse.not_contained, "NCR")} not contained yet.`];
    return [lead, "The rest is moving."];
  }
  if (pulse.open > 0)
    return [
      "Nothing needs you right now.",
      `${plural(pulse.open, "open NCR")} moving with others.`,
    ];
  return ["Your plant is on track.", "Nothing is open."];
}

function Spark({ values }: { values: number[] }) {
  const max = Math.max(1, ...values);
  return (
    <span aria-hidden className="qi-spark">
      {values.map((v, i) => (
        <span
          key={i}
          className="qi-bar"
          data-last={i === values.length - 1 ? "" : undefined}
          style={
            {
              height: `${Math.max(3, (v / max) * 28)}px`,
              "--i": i,
            } as React.CSSProperties
          }
        />
      ))}
    </span>
  );
}

type Tone = "danger" | "success" | "warning" | undefined;
const TONE: Record<NonNullable<Tone>, string> = {
  danger: "text-danger-fg",
  success: "text-success-fg",
  warning: "text-warning-fg",
};

function Kpi(props: {
  label: string;
  value: number | null;
  decimals?: number;
  unit?: string;
  note: string;
  tone?: Tone;
  valueTone?: Tone;
  spark?: number[];
}) {
  const {
    label,
    value,
    decimals = 0,
    unit,
    note,
    tone,
    valueTone,
    spark,
  } = props;
  return (
    <div className="qi-kpi">
      <span className="type-caption text-fg-muted">{label}</span>
      <span className="flex items-end justify-between gap-3">
        <span
          className={`qi-value tnum ${
            valueTone ? TONE[valueTone] : "text-fg-primary"
          }`}
        >
          {value === null ? "–" : <CountUp value={value} decimals={decimals} />}
          {unit && value !== null && (
            <span className="ml-1 font-sans text-[14px] font-medium text-fg-muted">
              {unit}
            </span>
          )}
        </span>
        {spark && <Spark values={spark} />}
      </span>
      <span className={`type-caption ${tone ? TONE[tone] : "text-fg-muted"}`}>
        {note}
      </span>
    </div>
  );
}

export function PulseStrip({ pulse }: { pulse: Pulse }) {
  const sort = pulse.parts_to_sort;
  return (
    <section
      aria-label="Plant pulse"
      className="qi-card qi-kpis pt-rise pt-rise-2"
    >
      <Kpi
        label="Open NCRs"
        value={pulse.open}
        note={
          pulse.raised_this_week
            ? `+${pulse.raised_this_week} this week`
            : "none raised this week"
        }
        spark={pulse.raised_weekly}
      />
      <Kpi
        label="Suspect parts to sort"
        value={sort}
        valueTone={sort > 0 ? "danger" : undefined}
        tone={sort > 0 ? "danger" : pulse.not_contained ? "warning" : "success"}
        note={
          sort > 0 && pulse.parts_to_sort_ncr
            ? `most on ${pulse.parts_to_sort_ncr}`
            : pulse.not_contained
            ? `${plural(pulse.not_contained, "NCR")} not contained yet`
            : "every suspect part sorted"
        }
      />
      <Kpi
        label="Median days to close an 8D"
        value={pulse.median_days_to_close}
        decimals={1}
        unit="d"
        note={
          pulse.closed_90d
            ? `${plural(pulse.closed_90d, "8D")} closed in 90 days`
            : "none closed in 90 days"
        }
      />
      <Kpi
        label="Customer complaints · 30 days"
        value={pulse.complaints_30d}
        note={
          pulse.escaped_items_30d
            ? `${plural(pulse.escaped_items_30d, "part")} returned`
            : "none in 30 days"
        }
      />
    </section>
  );
}

function railTone(n: Ncr, who: Who): string | undefined {
  const u = urgencyOf(n);
  if (u !== "none") return u;
  if (n.status === "in_review" && who.approve) return "info";
  return undefined;
}

export function NeedsYou({ mine, who }: { mine: Ncr[]; who: Who }) {
  if (mine.length === 0) {
    return (
      <section className="qi-card pt-rise pt-rise-3 flex flex-col items-center gap-3 px-8 py-14 text-center">
        <span className="flex size-12 items-center justify-center rounded-full border border-success-border bg-success-bg text-success-fg">
          <CheckCircle2 aria-hidden size={22} strokeWidth={1.75} />
        </span>
        <h2 className="type-title-3 text-fg-primary">
          Nothing needs you right now
        </h2>
        <p className="max-w-sm type-body-sm text-fg-secondary">
          New complaints and returned 8Ds land here first.
        </p>
        <Link
          href="/ncrs?tab=waiting"
          transitionTypes={["nav-forward"]}
          className="pt-btn pt-btn-ghost pt-btn-sm mt-2"
        >
          See what others are working on
        </Link>
      </section>
    );
  }
  const top = mine.slice(0, 3);
  return (
    <section aria-labelledby="needs-you" className="qi-card pt-rise pt-rise-3">
      <div className="flex items-center justify-between px-6 pt-6 pb-3">
        <h2 id="needs-you" className="type-title-3 text-fg-primary">
          Needs you{" "}
          <span className="font-normal text-fg-muted">
            · {top.length} of {mine.length}
          </span>
        </h2>
        <Link
          href="/ncrs"
          transitionTypes={["nav-forward"]}
          className="flex items-center gap-1.5 type-body-sm font-medium text-accent-fg hover:underline"
        >
          All NCRs <ArrowRight aria-hidden size={14} strokeWidth={2} />
        </Link>
      </div>
      <ul>
        {top.map((n, i) => (
          <li key={n.id}>
            <Link
              href={`/ncrs/${n.id}`}
              transitionTypes={["nav-forward"]}
              className="qi-row group"
              style={{ "--i": i } as React.CSSProperties}
            >
              <span
                aria-hidden
                className="qi-rail"
                data-tone={railTone(n, who)}
              />
              <span className="flex min-w-0 flex-col gap-1">
                <span className="truncate type-body font-semibold text-fg-primary">
                  {n.title}
                </span>
                <span className="truncate type-body-sm text-fg-muted">
                  <span className="font-mono text-[12.5px]">{n.number}</span>
                  {/* Number and age only: the full meta truncated into noise. */}
                  {" · "}raised {ago(n.created_at)}
                </span>
              </span>
              {/* No status chip: the rail colour and the verb on the button say it, and the row breathes. */}
              <span className="flex items-center gap-3">
                <span className="pt-btn pt-btn-ghost pt-btn-sm">
                  {nextAction(n, who)}{" "}
                  <ArrowRight
                    aria-hidden
                    size={15}
                    strokeWidth={2}
                    className="pt-arrow"
                  />
                </span>
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Where the pattern finder's AI card will sit. Until it exists, a quiet note: Signal forbids an
 *  AI claim without its evidence, so nothing here pretends to be one. */
export function PatternsSoon() {
  return (
    <section className="qi-card pt-rise pt-rise-3 flex flex-col gap-2.5 p-6">
      <span className="flex items-center justify-between gap-2">
        <span className="type-label text-fg-muted">Patterns</span>
        <span className="rounded-full border border-default bg-sunken px-2.5 py-0.5 type-caption text-fg-secondary">
          Coming next
        </span>
      </span>
      <p className="type-body-sm text-fg-secondary">
        Repeat defects across NCRs, like burrs that follow a die change, will
        show here with the records that prove them.
      </p>
    </section>
  );
}

export type Freshness = {
  at: Date | null;
  stale: boolean;
  plants: number;
  parts: number;
};

export function freshnessOf(
  health: DataHealth | null,
  now: Date
): Freshness | null {
  if (!health) return null;
  let at: Date | null = null;
  for (const p of health.plants) {
    const iso = p.last_import?.loaded_at ?? p.last_import?.created_at ?? null;
    if (iso && (!at || new Date(iso) > at)) at = new Date(iso);
  }
  const parts = health.plants.reduce((s, p) => s + p.parts, 0);
  return {
    at,
    stale: !at || now.getTime() - at.getTime() > 86_400_000,
    plants: health.plants.length,
    parts,
  };
}

export function FreshnessCard({ f }: { f: Freshness | null }) {
  const text = !f
    ? "MES data status unavailable"
    : !f.at
    ? "No MES data imported yet"
    : `MES data ${ago(f.at.toISOString())} · ${plural(
        f.parts,
        "part"
      )} on record`;
  const dot =
    !f || !f.at
      ? "bg-danger-solid"
      : f.stale
      ? "bg-warning-solid"
      : "bg-success-solid";
  return (
    <section className="qi-card pt-rise pt-rise-4 flex items-center gap-3 px-5 py-3.5 type-body-sm text-fg-secondary">
      <DatabaseZap
        aria-hidden
        size={16}
        strokeWidth={1.75}
        className="shrink-0 text-fg-muted"
      />
      <span aria-hidden className={`size-2 shrink-0 rounded-full ${dot}`} />
      <span className="min-w-0 flex-1">{text}</span>
      <Link
        href="/imports"
        transitionTypes={["nav-forward"]}
        className="flex items-center gap-1.5 font-medium text-accent-fg hover:underline"
      >
        Imports <ArrowRight aria-hidden size={14} strokeWidth={2} />
      </Link>
    </section>
  );
}

export function Banner({
  tone,
  children,
  action,
}: {
  tone: "warning" | "neutral";
  children: React.ReactNode;
  action?: React.ReactNode;
}) {
  const cls =
    tone === "warning"
      ? "border-warning-border bg-warning-bg text-warning-fg"
      : "border-default bg-sunken text-fg-secondary";
  const Icon = tone === "warning" ? AlertTriangle : Lock;
  return (
    <div
      role="status"
      className={`pt-rise pt-rise-2 flex items-center gap-3.5 rounded-[14px] border px-5 py-3.5 type-body-sm ${cls}`}
    >
      <Icon aria-hidden size={18} strokeWidth={1.75} className="shrink-0" />
      <span className="min-w-0 flex-1">{children}</span>
      {action}
    </div>
  );
}

export function ToolsRow({ me }: { me: Me }) {
  const built = QUALITY.tools.filter((t) => toolState(t, me) !== "soon");
  const soon = QUALITY.tools.filter((t) => toolState(t, me) === "soon");
  return (
    <section
      aria-labelledby="tools"
      className="pt-rise pt-rise-5 flex flex-col gap-3"
    >
      <h2 id="tools" className="type-label text-fg-muted">
        Your tools
      </h2>
      <div className="qi-card grid md:grid-cols-[1.3fr_1fr]">
        <ul className="divide-y divide-subtle">
          {built.map((t) => {
            const open = toolState(t, me) === "open";
            const inner = (
              <>
                <span
                  className={`pt-icon size-11 rounded-[12px] ${
                    open ? "" : "pt-icon-muted"
                  }`}
                >
                  <ToolIcon id={t.id} size={20} />
                </span>
                <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                  <span
                    className={`text-[15px] leading-[22px] font-semibold ${
                      open ? "text-fg-primary" : "text-fg-secondary"
                    }`}
                  >
                    {t.title}
                  </span>
                  <span className="type-body-sm text-fg-muted">
                    {open ? t.body : "No access · ask your admin"}
                  </span>
                </span>
                {open ? (
                  <ArrowRight
                    aria-hidden
                    size={18}
                    strokeWidth={1.75}
                    className="pt-arrow text-fg-muted"
                  />
                ) : (
                  <Lock
                    aria-hidden
                    size={16}
                    strokeWidth={1.75}
                    className="text-fg-muted"
                  />
                )}
              </>
            );
            return (
              <li key={t.id}>
                {open ? (
                  <Link
                    href={t.href!}
                    transitionTypes={["nav-forward"]}
                    className="group flex items-center gap-4 px-6 py-5 duration-fast hover:bg-sunken [&:hover_.pt-arrow]:translate-x-[3px]"
                  >
                    {inner}
                  </Link>
                ) : (
                  <div
                    aria-disabled="true"
                    className="flex items-center gap-4 px-6 py-5"
                  >
                    {inner}
                  </div>
                )}
              </li>
            );
          })}
        </ul>
        {soon.length > 0 && (
          <div className="flex flex-col justify-center gap-2.5 border-t border-subtle px-6 py-5 md:border-t-0 md:border-l">
            <span className="type-caption text-fg-muted">Coming next</span>
            <ul className="flex flex-wrap gap-2">
              {soon.map((t) => (
                <li
                  key={t.id}
                  className="rounded-full border border-default bg-sunken px-2.5 py-0.5 type-caption text-fg-secondary"
                >
                  {t.title}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </section>
  );
}
