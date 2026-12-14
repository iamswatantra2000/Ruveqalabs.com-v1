"use client";

import { useLayoutEffect, useRef } from "react";

const FMT = new Intl.NumberFormat("en-IN");

function format(n: number, decimals: number): string {
  return decimals ? n.toFixed(decimals) : FMT.format(Math.round(n));
}

/** A number that counts up once when it first appears (700 ms, ease-out). The server renders
 *  the final value, so it reads right without JS; screen readers always get the final value.
 *  Reduced motion: no count. */
export function CountUp({
  value,
  decimals = 0,
  className,
}: {
  value: number;
  decimals?: number;
  className?: string;
}) {
  const ref = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (
      !el ||
      value === 0 ||
      matchMedia("(prefers-reduced-motion: reduce)").matches
    )
      return;
    const start = performance.now();
    let raf = 0;
    const tick = (t: number) => {
      const p = Math.min(1, (t - start) / 700);
      el.textContent = format(value * (1 - (1 - p) ** 3), p < 1 ? 0 : decimals);
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    el.textContent = format(0, 0);
    raf = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(raf);
      el.textContent = format(value, decimals);
    };
  }, [value, decimals]);
  return (
    <span className={className} aria-label={format(value, decimals)}>
      <span ref={ref} aria-hidden>
        {format(value, decimals)}
      </span>
    </span>
  );
}
