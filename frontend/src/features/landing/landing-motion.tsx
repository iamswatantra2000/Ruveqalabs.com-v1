"use client";

import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { useEffect } from "react";

gsap.registerPlugin(ScrollTrigger, SplitText);

/** All motion on landing v2 (Figma motion spec 37:390), easing cubic-bezier(0.2, 0, 0, 1):
 *  - hero: the art wipes in left → right (the line draws, 900 ms), the sphere glows, the
 *    headline words blur in (40 ms stagger), the floating cards rise then drift (CSS);
 *  - sections rise once as they enter; the footer wordmark rises from a mask;
 *  - cursor spotlight on cards (fine pointers only);
 *  - drift pauses when the hero is off screen.
 *  The hero timeline waits for the logo intro to hand over (html[data-intro] "play" -> "done").
 *  The H1 is never hidden before JS (it is the LCP). Reduced motion: final state, no movement. */
export function LandingMotion() {
  useEffect(() => {
    const root = document.documentElement;
    root.classList.add("lp-js");
    const page = document.querySelector<HTMLElement>(".lp");
    if (!page) return;
    const q = gsap.utils.selector(page);
    const signal = "expo.out"; // closest GSAP curve to Signal's cubic-bezier(0.2, 0, 0, 1)
    const mm = gsap.matchMedia();

    mm.add("(prefers-reduced-motion: reduce)", () => {
      gsap.set(q("[data-lp]"), { autoAlpha: 1, clearProps: "clipPath,transform,filter" });
    });

    mm.add("(prefers-reduced-motion: no-preference)", () => {
      const title = q("[data-lp-words]")[0]; // line 2 keeps its gradient, so it moves as one piece
      const split = title ? SplitText.create(title, { type: "words", wordsClass: "lp-split-word" }) : undefined;
      const heroRise = q("#top [data-lp=rise]");

      const heroTl = gsap
        .timeline({ paused: true, defaults: { ease: signal, duration: 0.4 } })
        .fromTo(q("[data-lp=art]"), { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.9, ease: "power2.inOut" }, 0)
        .fromTo(q("[data-lp=sphere]"), { scale: 0.2, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: 0.5, ease: "back.out(2)" }, 0.85)
        .fromTo(split?.words ?? [], { y: 10, autoAlpha: 0, filter: "blur(8px)" }, { y: 0, autoAlpha: 1, filter: "blur(0px)", stagger: 0.04 }, 0.1)
        .fromTo(q("[data-lp-line]"), { y: 10, autoAlpha: 0, filter: "blur(8px)" }, { y: 0, autoAlpha: 1, filter: "blur(0px)" }, 0.22)
        .fromTo(heroRise, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.08, duration: 0.6 }, 0.35)
        .fromTo(q("[data-lp=float]"), { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.12, duration: 0.6 }, 0.95);

      // Start once the logo intro hands over (or at once when there is no intro).
      let handOver: MutationObserver | undefined;
      if (root.dataset.intro === "play") {
        handOver = new MutationObserver(() => {
          if (root.dataset.intro === "play") return;
          handOver?.disconnect();
          heroTl.play();
        });
        handOver.observe(root, { attributes: true, attributeFilter: ["data-intro"] });
      } else heroTl.play();

      // Sections rise once as they enter.
      q("[data-lp=rise]")
        .filter((el) => !heroRise.includes(el))
        .forEach((el) => {
          gsap.fromTo(el, { y: 24, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.7, ease: signal, scrollTrigger: { trigger: el, start: "top 88%", once: true } });
        });

      // Hero art eases away as the hero leaves (scrubbed, small).
      gsap.to(q("#top [data-lp=art]")[0] ?? [], { yPercent: 6, ease: "none", scrollTrigger: { trigger: "#top", start: "top top", end: "bottom top", scrub: 0.3 } });

      // Footer wordmark rises from its mask.
      gsap.fromTo(q("[data-lp=wordmark]"), { yPercent: 60, autoAlpha: 0 }, { yPercent: 0, autoAlpha: 1, duration: 0.6, ease: signal, scrollTrigger: { trigger: "[data-lp=wordmark]", start: "top 98%", once: true } });

      return () => {
        handOver?.disconnect();
        split?.revert();
      };
    });

    // Drift pauses when the hero is off screen.
    const hero = document.getElementById("top");
    const io = new IntersectionObserver(([e]) => page.classList.toggle("lp-paused", !(e?.isIntersecting ?? true)));
    if (hero) io.observe(hero);

    // Cursor spotlight on fine pointers: one listener for every .lp-spot card.
    const fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
    const onMove = (e: PointerEvent) => {
      const card = (e.target as HTMLElement | null)?.closest<HTMLElement>(".lp-spot");
      if (!card) return;
      const r = card.getBoundingClientRect();
      card.style.setProperty("--cx", `${e.clientX - r.left}px`);
      card.style.setProperty("--cy", `${e.clientY - r.top}px`);
    };
    if (fine) page.addEventListener("pointermove", onMove, { passive: true });

    return () => {
      mm.revert();
      io.disconnect();
      page.removeEventListener("pointermove", onMove);
      root.classList.remove("lp-js");
    };
  }, []);

  return null;
}
