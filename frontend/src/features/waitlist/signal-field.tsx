/** Background: pale noise traces drift in from the left and settle into one evidence line,
 *  the logo's story at page scale. While someone types in the form the noise calms down
 *  (site.css: .rq-stage:has(form:focus-within)). Decorative: hidden from assistive tech. */

const W = 1440;
const H = 900;
const MEET = { x: 700, y: 772 }; // where the noise settles into the evidence line

// Small seeded generator: the same field on server and client (no hydration mismatch).
function seeded(seed: number) {
  let s = seed;
  return () => {
    s = (s * 1664525 + 1013904223) % 4294967296;
    return s / 4294967296 - 0.5;
  };
}

function trace(startY: number, seed: number, amp: number): string {
  const rnd = seeded(seed);
  const pts: string[] = [];
  for (let x = -20; x <= MEET.x; x += 14) {
    const t = Math.max(0, x) / MEET.x;
    const settle = (1 - t) ** 1.5;
    const y = startY + (MEET.y - startY) * (t * t * (3 - 2 * t)) + rnd() * amp * settle;
    pts.push(`${x.toFixed(0)},${y.toFixed(1)}`);
  }
  return `M${pts.join(" L")}`;
}

const STARTS = [430, 500, 570, 640, 710, 790, 860, 930];
const NOISY = STARTS.map((y, i) => ({ d: trace(y, i * 97 + 13, 44) }));
const CALM = STARTS.map((y, i) => trace(y, i * 97 + 13, 8));
const EVIDENCE = `M${MEET.x} ${MEET.y} H${W + 20}`;

export function SignalField() {
  return (
    <svg
      aria-hidden
      data-field className="rq-field pointer-events-none absolute inset-0 -z-10 h-full w-full"
      viewBox={`0 0 ${W} ${H}`}
      preserveAspectRatio="xMidYMax slice"
      fill="none"
    >
      <defs>
        <pattern id="rq-grid" width="28" height="28" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="1" className="fill-subtle" />
        </pattern>
      </defs>
      <rect width={W} height={H} fill="url(#rq-grid)" className="rq-grid" />
      <g className="rq-noisy">
        {NOISY.map(({ d }) => (
          <path key={d} d={d} pathLength={1} className="rq-trace stroke-strong" strokeWidth={1} strokeLinecap="round" />
        ))}
      </g>
      <g className="rq-calm">
        {CALM.map((d) => (
          <path key={d} d={d} className="stroke-strong" strokeWidth={1} strokeLinecap="round" />
        ))}
      </g>
      <path d={EVIDENCE} pathLength={1} className="rq-trace rq-evidence stroke-accent-fg" strokeWidth={1.5} strokeLinecap="round" />
      <path d={EVIDENCE} pathLength={1} className="rq-pulse stroke-accent-fg" strokeWidth={3} strokeLinecap="round" />
    </svg>
  );
}
