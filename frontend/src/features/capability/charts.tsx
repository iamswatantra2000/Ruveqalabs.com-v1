import type { CapabilityDetail } from "@/lib/api/types";

import { FAIR, GOOD, solid, two } from "./words";

const W = 1054;

/** Where the parts fall (Figma 60:1135): bars of the bins, red outside the limits, the limits and
 *  the average as lines, the centre of the limits as a thin line labelled on top. */
export function Histogram({ d }: { d: CapabilityDetail }) {
  const r = d.row;
  const H = 200;
  const TOP = 30;
  const bins = d.bins;
  const first = bins[0];
  const last = bins.at(-1);
  if (!first || !last) return null;
  const lo = Math.min(first.start, r.low ?? Infinity);
  const hi = Math.max(last.end, r.high ?? -Infinity);
  const pad = (hi - lo) * 0.03;
  const x = (v: number) => ((v - (lo - pad)) / (hi - lo + 2 * pad)) * W;
  const most = Math.max(...bins.map((b) => b.parts));
  const out = (b: { start: number; end: number }) =>
    (r.high !== null && b.start >= r.high) || (r.low !== null && b.end <= r.low);
  const u = r.unit ? ` ${r.unit}` : "";
  const fmt = (v: number) => String(Number(v.toPrecision(5)));
  const centre = r.low !== null && r.high !== null ? (r.low + r.high) / 2 : null;
  const top: { at: number; text: string; color: string }[] = [];
  if (r.low !== null) top.push({ at: r.low, text: `Lower limit ${fmt(r.low)}`, color: "var(--danger-fg)" });
  if (centre !== null) top.push({ at: centre, text: `Centre ${fmt(centre)}`, color: "var(--fg-muted)" });
  if (r.high !== null) top.push({ at: r.high, text: `Upper limit ${fmt(r.high)}`, color: "var(--danger-fg)" });
  const said = `${d.row.parts} parts; ${d.outside} outside the limits; average ${r.mean !== null ? fmt(r.mean) : "unknown"}${u}.`;

  return (
    <svg role="img" aria-label={said} viewBox={`0 0 ${W} ${TOP + H + 30}`} className="tnum block h-auto w-full text-[12px]">
      {bins.map((b) => {
        const h = Math.max(2, (b.parts / most) * (H - 20));
        const bad = out(b);
        return (
          <rect
            key={b.start}
            x={x(b.start) + 1.5}
            width={Math.max(1, x(b.end) - x(b.start) - 3)}
            y={TOP + H - h}
            height={h}
            rx={2}
            fill={bad ? "var(--danger-solid)" : "var(--accent-bg)"}
            fillOpacity={bad ? 1 : 0.35}
          />
        );
      })}
      <line x1={0} x2={W} y1={TOP + H} y2={TOP + H} stroke="var(--border-default)" />
      {centre !== null && <line x1={x(centre)} x2={x(centre)} y1={TOP} y2={TOP + H} stroke="var(--border-strong)" />}
      {[r.low, r.high].map((v) =>
        v === null ? null : <line key={v} x1={x(v)} x2={x(v)} y1={TOP} y2={TOP + H} stroke="var(--danger-fg)" strokeWidth={2} />,
      )}
      {r.mean !== null && (
        <>
          <line x1={x(r.mean)} x2={x(r.mean)} y1={TOP} y2={TOP + H} stroke="var(--fg-primary)" strokeWidth={1.5} />
          <text x={Math.min(Math.max(x(r.mean), 60), W - 60)} y={TOP + H + 20} textAnchor="middle" fill="var(--fg-primary)" fontWeight={500}>
            Average {fmt(r.mean)}
          </text>
        </>
      )}
      {top.map((t) => (
        <text key={t.text} x={Math.min(Math.max(x(t.at), 60), W - 60)} y={TOP - 10} textAnchor="middle" fill={t.color} fontWeight={500}>
          {t.text}
        </text>
      ))}
    </svg>
  );
}

/** Monday of an ISO week "2026-W47", as a UTC date. */
function monday(week: string): Date {
  const [y = 1970, w = 1] = week.split("-W").map(Number);
  const jan4 = new Date(Date.UTC(y, 0, 4));
  const start = new Date(jan4);
  start.setUTCDate(jan4.getUTCDate() - ((jan4.getUTCDay() + 6) % 7) + (w - 1) * 7);
  return start;
}

function isoWeek(d: Date): string {
  const t = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
  t.setUTCDate(t.getUTCDate() - ((t.getUTCDay() + 6) % 7) + 3); // the week's Thursday
  const jan4 = new Date(Date.UTC(t.getUTCFullYear(), 0, 4));
  const w = 1 + Math.round(((t.getTime() - jan4.getTime()) / 86400000 - 3 + ((jan4.getUTCDay() + 6) % 7)) / 7);
  return `${t.getUTCFullYear()}-W${String(w).padStart(2, "0")}`;
}

/** Week by week (Figma 60:1135): one bar per plant week, coloured by the same targets; a week
 *  between two measured weeks with no parts says so. */
export function WeekBars({ d }: { d: CapabilityDetail }) {
  const got = new Map(d.trend.map((p) => [p.week, p.cpk]));
  const weeks: string[] = [];
  const first = d.trend[0];
  const final = d.trend.at(-1);
  if (first && final) {
    const last = monday(final.week).getTime();
    for (let at = monday(first.week); at.getTime() <= last; at = new Date(at.getTime() + 7 * 86400000)) weeks.push(isoWeek(at));
  }
  const H = 140;
  const TOP = 24;
  const most = Math.max(2, ...d.trend.map((p) => (p.cpk ?? 0) + 0.3));
  const y = (v: number) => TOP + H - (Math.max(v, 0) / most) * H;
  const slot = (W - 120) / Math.max(weeks.length, 1);
  const said = d.trend.map((p) => `${p.week}: ${p.cpk === null ? "no number" : two(p.cpk)}`).join("; ");

  return (
    <svg role="img" aria-label={said} viewBox={`0 0 ${W} ${TOP + H + 30}`} className="tnum block h-auto w-full text-[12px]">
      {[
        [GOOD, `Target ${GOOD}`],
        [FAIR, String(FAIR)],
      ].map(([v, label]) => (
        <g key={label}>
          <line x1={0} x2={W} y1={y(Number(v))} y2={y(Number(v))} stroke="var(--border-default)" strokeDasharray="4 4" />
          <text x={W} y={y(Number(v)) - 6} textAnchor="end" fill="var(--fg-muted)">
            {label}
          </text>
        </g>
      ))}
      <line x1={0} x2={W} y1={TOP + H} y2={TOP + H} stroke="var(--border-default)" />
      {weeks.map((w, i) => {
        const cx = i * slot + slot / 2;
        const v = got.get(w);
        return (
          <g key={w}>
            {v === undefined || v === null ? (
              <text x={cx} y={TOP + H - 10} textAnchor="middle" fill="var(--fg-muted)">
                No parts
              </text>
            ) : (
              <>
                <rect x={cx - 20} width={40} y={y(v)} height={Math.max(3, TOP + H - y(v))} rx={4} fill={solid(v)} />
                <text x={cx} y={y(v) - 8} textAnchor="middle" fill="var(--fg-primary)" fontWeight={600} fontSize={13}>
                  {two(v)}
                </text>
              </>
            )}
            <text x={cx} y={TOP + H + 20} textAnchor="middle" fill="var(--fg-secondary)">
              {w.split("-")[1]}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
