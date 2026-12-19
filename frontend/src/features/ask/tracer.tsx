"use client";

import { useEffect, useId, useRef } from "react";

/** The assistant: a ball of dots (Figma "Chat/Tracer"). It turns only while it looks something
 *  up, and never when reduced motion is on. */
export function Tracer({ size, busy = false }: { size: "large" | "small"; busy?: boolean }) {
  const { dots, px, dot } = BALLS[size];
  const id = useId();
  const ball = useRef<SVGGElement>(null);
  const turned = useRef(0);

  useEffect(() => {
    if (!busy || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let before = performance.now();
    let frame = requestAnimationFrame(function turn(now) {
      turned.current += (now - before) / 900;
      before = now;
      Array.from(ball.current?.children ?? []).forEach((c, i) => {
        for (const [k, v] of Object.entries(place(dots[i]!, turned.current, dot))) c.setAttribute(k, v);
      });
      frame = requestAnimationFrame(turn);
    });
    return () => cancelAnimationFrame(frame);
  }, [busy, dots, dot]);

  return (
    <svg aria-hidden viewBox="0 0 100 100" width={px} height={px} className="shrink-0">
      <linearGradient id={id} gradientUnits="userSpaceOnUse" x1="10" y1="10" x2="90" y2="90">
        <stop offset="0" stopColor="var(--accent-bg)" />
        <stop offset="1" stopColor="var(--ai-solid)" />
      </linearGradient>
      <g ref={ball} fill={`url(#${id})`}>
        {dots.map((d, i) => (
          <circle key={i} {...place(d, 0, dot)} />
        ))}
      </g>
    </svg>
  );
}

type Dot = { y: number; around: number; angle: number };

/** Evenly spread over a ball (a Fibonacci sphere). */
const spread = (n: number): Dot[] =>
  Array.from({ length: n }, (_, i) => {
    const y = 1 - (2 * (i + 0.5)) / n;
    return { y, around: Math.sqrt(1 - y * y), angle: i * 2.39996 + 0.5 };
  });

const BALLS = {
  large: { dots: spread(190), px: 112, dot: [0.7, 2.1] as const },
  small: { dots: spread(34), px: 32, dot: [4.2, 4.6] as const },
};

/** Where a dot is seen from the front; the ones behind shrink away. */
function place(d: Dot, turned: number, [least, more]: readonly [number, number]) {
  const depth = Math.sin(d.angle + turned) * d.around;
  const r = Math.min(1, Math.max(0, (depth + 0.35) / 0.3)) * (least + Math.max(0, depth) * more);
  return { cx: (50 + Math.cos(d.angle + turned) * d.around * 42).toFixed(2), cy: (50 + d.y * 42).toFixed(2), r: r.toFixed(2) };
}
