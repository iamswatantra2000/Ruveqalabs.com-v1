import type { ParetoDetail } from "@/lib/api/types";

import { rate, wk } from "./words";

const W = 1054;

/** Rejected parts per 1,000 checked, every week with parts checked; the newest week in warning
 *  when the defect is rising there. */
export function WeekRates({ d }: { d: ParetoDetail }) {
  const H = 120;
  const TOP = 26;
  const most = Math.max(0.5, ...d.trend.map((p) => p.rate ?? 0));
  const y = (v: number) => TOP + H - (v / most) * H;
  const slot = W / Math.max(d.trend.length, 1);
  const said = d.trend.map((p) => `${p.week}: ${rate(p.rate) || "0"} per 1,000`).join("; ");
  return (
    <svg role="img" aria-label={said} viewBox={`0 0 ${W} ${TOP + H + 30}`} className="tnum block h-auto w-full text-[12px]">
      <line x1={0} x2={W} y1={TOP + H} y2={TOP + H} stroke="var(--border-default)" />
      {d.trend.map((p) => {
        const i = d.trend.indexOf(p);
        const cx = i * slot + slot / 2;
        const v = p.rate ?? 0;
        const hot = d.bar.rising && p.week === d.latest_week;
        return (
          <g key={p.week}>
            <rect x={cx - 18} width={36} y={y(v)} height={Math.max(3, TOP + H - y(v))} rx={4} fill={hot ? "var(--warning-solid)" : v ? "var(--accent-bg)" : "var(--border-strong)"} />
            <text x={cx} y={y(v) - 8} textAnchor="middle" fill="var(--fg-primary)" fontWeight={600} fontSize={13}>
              {rate(p.rate) || "0"}
            </text>
            <text x={cx} y={TOP + H + 20} textAnchor="middle" fill="var(--fg-secondary)">
              {wk(p.week)}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
