import { count, nameOf, value, withUnit } from "./words";
import type { DriftDetail, DriftWarning } from "@/lib/api/types";
import { day, dayTime, time } from "@/lib/plant-time";

type Point = { at: number; v: number };
const points = (w: DriftWarning): Point[] => w.chart.map(([at, v]) => ({ at: Date.parse(at), v }));
/** The line, broken where the plant made nothing for a while: a straight bridge there would
 *  look like real data. A gap is six times the usual time between averages, or more. */
function path(ps: Point[], x: (at: number) => number, y: (v: number) => number, gap: number): string {
  return ps.map((p, i) => `${i && p.at - ps[i - 1]!.at <= gap ? "L" : "M"}${x(p.at).toFixed(1)} ${y(p.v).toFixed(1)}`).join("");
}

function gapOf(ps: Point[]): number {
  const steps = ps.slice(1).map((p, i) => p.at - ps[i]!.at).sort((a, b) => a - b);
  return 6 * (steps[Math.floor(steps.length / 2)] ?? 0) || Infinity;
}

/** Before the drift, and since. They share one point, so the line has no gap. */
function split(w: DriftWarning): [Point[], Point[]] {
  const all = points(w);
  const at = all.findIndex((p) => p.at >= Date.parse(w.started_at));
  if (at < 0) return [all, []];
  return [all.slice(0, at + 1), all.slice(at)];
}

/** The small picture in the list: only the shape. The words beside it say the rest. */
export function Spark({ w }: { w: DriftWarning }) {
  const [before, since] = split(w);
  const all = points(w);
  if (all.length < 2) return <span className="w-[200px] shrink-0" />;
  const [from, to] = [all[0]!.at, all.at(-1)!.at];
  const low = Math.min(...all.map((p) => p.v));
  const high = Math.max(...all.map((p) => p.v));
  const x = (at: number) => 2 + ((at - from) / (to - from || 1)) * 196;
  const y = (v: number) => 42 - ((v - low) / (high - low || 1)) * 40;
  const gap = gapOf(all);
  return (
    <svg aria-hidden viewBox="0 0 200 44" width={200} height={44} fill="none" strokeLinejoin="round" strokeLinecap="round" className="shrink-0">
      <path d={path(before, x, y, gap)} stroke="var(--fg-muted)" strokeWidth={1.5} />
      <path d={path(since, x, y, gap)} stroke="var(--warning-solid)" strokeWidth={2.5} />
    </svg>
  );
}

const [W, H, LEFT, RIGHT, TOP, BOTTOM] = [1120, 372, 48, 156, 46, 46];

/** One chart: the averages, what is normal, and the limit it is moving towards. */
export function Chart({ w }: { w: DriftDetail }) {
  const [before, since] = split(w);
  const all = points(w);
  const last = all.at(-1);
  if (!last || all.length < 2) return null;
  const tz = w.time_zone;
  const limit = w.now > w.normal ? w.high : w.low;
  const seen = [...all.map((p) => p.v), w.normal, w.now];
  const reach = Math.max(...seen) - Math.min(...seen) || 1;
  // A limit that is far away would press the line flat; then it is only told in words.
  const near = limit !== null && Math.abs(limit - w.now) < 3 * reach;
  if (near) seen.push(limit);
  const pad = (Math.max(...seen) - Math.min(...seen)) * 0.08;
  const [low, high] = [Math.min(...seen) - pad, Math.max(...seen) + pad];
  const from = all[0]!.at;
  const span = last.at - from || 1;
  const x = (at: number) => LEFT + ((at - from) / span) * (W - LEFT - RIGHT);
  const y = (v: number) => TOP + ((high - v) / (high - low)) * (H - TOP - BOTTOM);
  const gap = gapOf(all);
  const start = Math.min(Math.max(x(Date.parse(w.started_at)), LEFT), W - RIGHT);
  const change = w.changes.map((c) => Date.parse(c.at)).find((at) => at > from && at < last.at);

  const labels = [
    { at: y(w.normal), text: `Normal ${value(w, w.normal)}`, strong: false },
    ...(near ? [{ at: y(limit), text: `Limit ${value(w, limit)}`, strong: false }] : []),
    { at: y(last.v), text: `Now ${withUnit(w, value(w, w.now))}`, strong: true },
  ].sort((a, b) => a.at - b.at);
  // Never on top of each other, and never below the chart.
  labels.forEach((l, i) => i && (l.at = Math.max(l.at, labels[i - 1]!.at + 20)));
  labels.reduceRight((next, l) => (l.at = Math.min(l.at, next - 20)), H - BOTTOM + 24);

  const days = span > 4 * 86_400_000;
  const tick = (at: number) => (days ? day(new Date(at), tz) : span > 86_400_000 ? dayTime(new Date(at), tz) : time(new Date(at), tz));
  const ticks = [0, 1, 2, 3, 4].map((i) => from + (span * i) / 4);
  const said = `${nameOf(w)}, average of 25 parts at a time. Normal is ${withUnit(w, value(w, w.normal))}, now ${withUnit(w, value(w, w.now))}${limit === null ? "" : `, the limit is ${withUnit(w, value(w, limit))}`}. ${count(w.parts)} parts since ${dayTime(w.started_at, tz)}.`;
  const right = start > W - RIGHT - 180; // a fresh drift: the label goes to its left
  return (
    <figure className="qi-card pt-rise pt-rise-2">
      <svg role="img" aria-label={said} viewBox={`0 0 ${W} ${H}`} fill="none" strokeLinejoin="round" className="tnum block h-auto w-full text-[14px]">
        <rect x={start} y={TOP} width={W - RIGHT - start} height={H - TOP - BOTTOM} fill="var(--warning-bg)" />
        <text x={right ? W - RIGHT : start} textAnchor={right ? "end" : "start"} y={TOP - 14} fill="var(--fg-primary)" fontWeight={500}>
          Since {dayTime(w.started_at, tz)}
        </text>
        <line x1={LEFT} x2={W - RIGHT} y1={y(w.normal)} y2={y(w.normal)} stroke="var(--border-strong)" strokeWidth={1.5} strokeDasharray="2 4" />
        {near && <line x1={LEFT} x2={W - RIGHT} y1={y(limit)} y2={y(limit)} stroke="var(--danger-fg)" strokeWidth={1.5} strokeDasharray="6 5" />}
        {change !== undefined && <line x1={x(change)} x2={x(change)} y1={TOP} y2={H - BOTTOM} stroke="var(--fg-primary)" strokeWidth={1.5} />}
        <path d={path(before, x, y, gap)} stroke="var(--fg-secondary)" strokeWidth={2} />
        <path d={path(since, x, y, gap)} stroke="var(--warning-solid)" strokeWidth={3} />
        <circle cx={x(last.at)} cy={y(last.v)} r={6} fill="var(--warning-solid)" stroke="var(--bg-surface)" strokeWidth={2} />
        {labels.map((l) => (
          <text key={l.text} x={W - RIGHT + 14} y={l.at + 5} fill={l.strong ? "var(--fg-primary)" : "var(--fg-secondary)"} fontWeight={l.strong ? 600 : 400}>
            {l.text}
          </text>
        ))}
        {ticks.map((at, i) => (
          <text key={i} x={x(at)} y={H - 18} textAnchor={i === 0 ? "start" : "middle"} fill="var(--fg-muted)" fontSize={13}>
            {tick(at)}
          </text>
        ))}
      </svg>
    </figure>
  );
}
