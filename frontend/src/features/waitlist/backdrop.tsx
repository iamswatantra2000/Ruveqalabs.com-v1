/** Site background: soft cobalt washes, slow concentric rings centred on the card (like a gauge
 *  or a measuring target), a cobalt sphere orbiting the outer ring (clear of the text) (the logo's root-cause sphere)
 *  and fine crosshair marks. Decorative only; GSAP moves it (site-motion.tsx). */

const RINGS = [210, 330, 470, 630];
// Crosshairs sit on the rings: [ring index, angle in degrees].
const MARKS: [number, number][] = [[1, 200], [1, 20], [2, 135], [2, 310], [3, 250], [3, 60]];

function at(r: number, deg: number) {
  const a = (deg * Math.PI) / 180;
  return { x: Math.cos(a) * r, y: Math.sin(a) * r };
}

export function Backdrop() {
  return (
    <div aria-hidden data-anim="backdrop" className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
      <div data-parallax className="absolute inset-0">
        <div className="rq-wash rq-wash-a" />
        <div className="rq-wash rq-wash-b" />
      </div>
      <svg className="absolute top-[58%] left-1/2 h-[1400px] w-[1400px] -translate-x-1/2 -translate-y-1/2" viewBox="-700 -700 1400 1400" fill="none">
        {RINGS.map((r, i) => (
          <g key={r} data-ring={i} className="rq-ring">
            <circle r={r} className="stroke-default" strokeWidth={1} strokeDasharray={i % 2 ? "1 7" : "3 9"} />
            {i === 3 && (
              <g data-orbit>
                <circle cx={r} cy={0} r={10} className="fill-accent-bg rq-orbit-glow" />
                <circle cx={r} cy={0} r={4.5} className="fill-accent-bg" />
              </g>
            )}
          </g>
        ))}
        {MARKS.map(([ring, deg]) => {
          const { x, y } = at(RINGS[ring] ?? 0, deg);
          return (
            <g key={`${ring}-${deg}`} data-mark transform={`translate(${x.toFixed(1)} ${y.toFixed(1)})`} className="stroke-strong">
              <line x1={-6} x2={6} y1={0} y2={0} strokeWidth={1} />
              <line x1={0} x2={0} y1={-6} y2={6} strokeWidth={1} />
            </g>
          );
        })}
      </svg>
      <div className="rq-veil" />
    </div>
  );
}
