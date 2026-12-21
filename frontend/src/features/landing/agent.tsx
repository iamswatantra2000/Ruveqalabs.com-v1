"use client";

import { useEffect, useRef, useState } from "react";

import { Tracer } from "@/features/ask/tracer";

import { AGENT } from "./content";
import { AiChip } from "./parts";
import { AgentVideoButton } from "./video-dialog";

/** 03b Quality agent promo (Figma 131:857). The Tracer mark is the one used in the app; it turns
 *  once on mount, so it is re-mounted (key) when the card first scrolls into view: one turn, no loop.
 *  Under reduced motion Tracer stays still by itself. */
export function AgentSection() {
  const ref = useRef<HTMLDivElement>(null);
  const [seen, setSeen] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(
      ([e]) => {
        if (e?.isIntersecting) {
          setSeen(true);
          io.disconnect();
        }
      },
      { threshold: 0.4 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <section id="agent" aria-labelledby="agent-title" className="py-10 lg:py-16">
      <div className="lp-container">
        <div ref={ref} data-lp="rise" className="lp-agent relative isolate flex flex-col items-center gap-8 overflow-hidden rounded-[28px] px-6 py-10 text-center md:flex-row md:gap-14 md:px-12 md:text-left lg:rounded-[32px] lg:px-16 lg:py-14">
          <div className="relative grid size-[120px] shrink-0 place-items-center md:size-[234px]">
            <span aria-hidden className="lp-agent-halo absolute inset-0 rounded-full" />
            <span className="md:hidden"><Tracer key={String(seen)} size="large" px={72} /></span>
            <span className="hidden md:block"><Tracer key={String(seen)} size="large" px={180} /></span>
          </div>
          <div className="flex flex-col items-center gap-5 md:items-start">
            <AiChip>{AGENT.chip}</AiChip>
            <h2 id="agent-title" className="font-display text-[34px] leading-[38px] font-semibold tracking-[-0.03em] text-fg-primary lg:text-[44px] lg:leading-[48px]">
              {AGENT.title}
            </h2>
            <p className="max-w-[560px] text-[17px] leading-[26px] text-fg-secondary lg:text-[20px] lg:leading-[30px]">{AGENT.body}</p>
            <AgentVideoButton src={AGENT.video.src} poster={AGENT.video.poster} label={AGENT.video.label}>
              {AGENT.cta}
            </AgentVideoButton>
          </div>
        </div>
      </div>
    </section>
  );
}
