"use client";

import gsap from "gsap";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
import { MotionPathPlugin } from "gsap/MotionPathPlugin";
import { ScrambleTextPlugin } from "gsap/ScrambleTextPlugin";
import { ScrollSmoother } from "gsap/ScrollSmoother";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { useEffect } from "react";

gsap.registerPlugin(ScrollTrigger, ScrollSmoother, SplitText, DrawSVGPlugin, MotionPathPlugin, ScrambleTextPlugin);

const NAV_OFFSET = 96; // fixed nav height + gap; anchors land below it

/** Scroll to an element or "#id": smoothly with ScrollSmoother when it runs, natively otherwise.
 *  Used by in-page links here and by console.tsx. */
export function scrollToTarget(target: string | Element, smooth = true) {
  const el = typeof target === "string" ? document.querySelector(target) : target;
  if (!el) return;
  const smoother = ScrollSmoother.get();
  if (smoother) smoother.scrollTo(el, smooth, `top ${NAV_OFFSET}px`);
  else el.scrollIntoView({ behavior: smooth ? "smooth" : "auto" });
}

/** All motion on the landing page (Landing v3, handoff-v3.md "Motion"), Signal easing:
 *  - hero: the photo develops, the headline words blur in and the underline draws; the stage
 *    floats fade up 12 px, 60 ms apart; the evidence line draws once (1.2 s, ease-out) from the
 *    defect to the genealogy, the AI root cause and down into the product section;
 *  - after that only the camera's scan line moves (slow, with a long pause);
 *  - the story rail plays once: each step rises as the lit line reaches it; the Tracer turns once as it enters (agent.tsx);
 *  - sections rise once as they enter; the footer wordmark rises from a mask;
 *  - magnetic primary buttons and a cursor spotlight on cards (fine pointers only);
 *  - smooth scrolling: GSAP ScrollSmoother (#smooth-wrapper / #smooth-content) on fine pointers.
 *  No other loops. The hero waits for the logo intro (html[data-intro] "play" -> "done").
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

    // Smooth scrolling. Created before any ScrollTrigger so they all follow it.
    mm.add("(prefers-reduced-motion: no-preference) and (hover: hover) and (pointer: fine)", () => {
      const smoother = ScrollSmoother.create({ wrapper: "#smooth-wrapper", content: "#smooth-content", smooth: 1.1, effects: true, smoothTouch: false });
      root.classList.add("lp-smooth");
      // Arriving with a hash (e.g. /#faq): jump there once layout settles.
      if (window.location.hash.length > 1) {
        const hash = window.location.hash;
        window.setTimeout(() => scrollToTarget(hash, false), 60);
      }
      return () => {
        smoother.kill();
        root.classList.remove("lp-smooth");
      };
    });

    // In-page links ("#faq", "#book" …) scroll smoothly, with or without the smoother.
    const onAnchor = (ev: MouseEvent) => {
      if (ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      const a = (ev.target as Element | null)?.closest<HTMLAnchorElement>('a[href^="#"]');
      const id = a?.getAttribute("href");
      if (!a || !id || id === "#" || id === "#main") return; // the skip link keeps native focus behaviour
      const el = document.querySelector(id);
      if (!el) return;
      ev.preventDefault();
      const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      scrollToTarget(el, !reduce);
      window.history.pushState(null, "", id);
    };
    document.addEventListener("click", onAnchor);

    mm.add("(prefers-reduced-motion: reduce)", () => {
      gsap.set(q("[data-lp]"), { autoAlpha: 1, clearProps: "clipPath,transform,filter" });
    });

    mm.add("(prefers-reduced-motion: no-preference)", () => {
      const title = q("[data-lp-words]")[0]; // line 2 keeps its gradient, so it moves as one piece
      const split = title ? SplitText.create(title, { type: "words", wordsClass: "lp-split-word" }) : undefined;
      const heroRise = q("#top [data-lp=rise]");

      // ---- Hero: photo in, headline, floats, then the evidence line draws once. ------------
      const floats = q("#top [data-lp=float]");
      const evidence = q("[data-lp-evidence]");
      const scan = q("#top [data-lp-scan]");
      gsap.set(q("[data-lp-underline]"), { drawSVG: "0%" });
      gsap.set(evidence, { drawSVG: "0%" });

      const heroTl = gsap
        .timeline({ paused: true, defaults: { ease: signal, duration: 0.5 } })
        .fromTo(q("#top [data-lp=art]"), { clipPath: "inset(0 100% 0 0)", scale: 1.06 }, { clipPath: "inset(0 0% 0 0)", scale: 1, duration: 1.4, ease: "power3.inOut" }, 0)
        .fromTo(split?.words ?? [], { y: 10, autoAlpha: 0, filter: "blur(8px)" }, { y: 0, autoAlpha: 1, filter: "blur(0px)", stagger: 0.04 }, 0.1)
        .fromTo(q("#top [data-lp-line]"), { y: 10, autoAlpha: 0, filter: "blur(8px)" }, { y: 0, autoAlpha: 1, filter: "blur(0px)" }, 0.22)
        .to(q("[data-lp-underline]"), { drawSVG: "100%", duration: 0.9, ease: "power2.inOut" }, 0.55)
        .fromTo(heroRise, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.08, duration: 0.6 }, 0.35)
        .fromTo(floats, { y: 12, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.06, duration: 0.6 }, 0.7)
        .to(evidence, { drawSVG: "100%", duration: 1.2, ease: "power2.out" }, 1.1)
        .call(() => idle.play(), [], 2.4);

      // The one thing that keeps moving: the scan line sweeps the camera, then rests.
      const idle = gsap
        .timeline({ paused: true, repeat: -1, repeatDelay: 4 })
        .fromTo(scan, { top: "8%", autoAlpha: 0 }, { top: "92%", autoAlpha: 1, duration: 3.2, ease: "none" })
        .to(scan, { autoAlpha: 0, duration: 0.4 }, "-=0.4");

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
      // On desktop the story steps play with their rail (below), not on their own.
      const railOn = window.matchMedia("(min-width: 1024px)").matches && q("[data-lp-rail]").length > 0;
      q("[data-lp=rise], [data-lp=float]")
        .filter((el) => !el.closest("#top") && !(railOn && el.hasAttribute("data-lp-step")))
        .forEach((el) => {
          gsap.fromTo(el, { y: 24, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.7, ease: signal, scrollTrigger: { trigger: el, start: "top 88%", once: true } });
        });

      // Story rail (desktop): plays once. Each step rises as the lit line reaches its node
      // (node centres sit at 12.5 / 37.5 / 62.5 % of the row; the lit part is 62 % wide).
      const rail = q("[data-lp-rail]")[0];
      if (rail && railOn) {
        const steps = q("[data-lp-step]");
        const beat = 0.5;
        const railTl = gsap.timeline({ paused: true, defaults: { ease: signal } });
        gsap.set(rail, { scaleX: 0 });
        steps.forEach((step, i) => {
          railTl.fromTo(step, { y: 24, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6 }, i * beat);
        });
        railTl
          .to(rail, { scaleX: 0.2, duration: 0.3, ease: "power2.out" }, 0.05)
          .to(rail, { scaleX: 0.6, duration: beat, ease: "power1.inOut" }, beat - 0.2)
          .to(rail, { scaleX: 1, duration: beat, ease: "power1.inOut" }, 2 * beat - 0.2);
        ScrollTrigger.create({ trigger: rail, start: "top 80%", once: true, onEnter: () => railTl.play() });
      }

      const fineHover = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
      // Magnetic primary buttons: they lean toward the pointer, then spring back.
      const magnets = q("[data-magnetic]").map((el) => {
        const mx = gsap.quickTo(el, "x", { duration: 0.4, ease: "power3.out" });
        const my = gsap.quickTo(el, "y", { duration: 0.4, ease: "power3.out" });
        const move = (ev: Event) => {
          const e = ev as PointerEvent;
          const r = el.getBoundingClientRect();
          mx((e.clientX - (r.left + r.width / 2)) * 0.22);
          my((e.clientY - (r.top + r.height / 2)) * 0.3);
        };
        const leave = () => {
          gsap.to(el, { x: 0, y: 0, duration: 0.7, ease: "elastic.out(1, 0.4)" });
        };
        if (fineHover) {
          el.addEventListener("pointermove", move);
          el.addEventListener("pointerleave", leave);
        }
        return { el, move, leave };
      });

      // FAQ: the heading column stays put while the questions scroll (CSS sticky can't work
      // inside the transformed smooth content, so it is pinned here on wide screens).
      const faqHead = q("[data-lp-pin]")[0];
      const faqList = q("[data-lp-pin-until]")[0];
      if (faqHead && faqList && window.matchMedia("(min-width: 1024px)").matches) {
        ScrollTrigger.create({ trigger: faqHead, pin: true, pinSpacing: false, start: `top ${NAV_OFFSET + 32}px`, endTrigger: faqList, end: () => `bottom ${NAV_OFFSET + 32 + faqHead.offsetHeight}px` });
      }

      // Footer wordmark rises from its mask.
      gsap.fromTo(q("[data-lp=wordmark]"), { yPercent: 60, autoAlpha: 0 }, { yPercent: 0, autoAlpha: 1, duration: 0.6, ease: signal, scrollTrigger: { trigger: "[data-lp=wordmark]", start: "top 98%", once: true } });

      return () => {
        handOver?.disconnect();
        split?.revert();
        idle.kill();
        magnets.forEach(({ el, move, leave }) => {
          el.removeEventListener("pointermove", move);
          el.removeEventListener("pointerleave", leave);
        });
      };
    });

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
      page.removeEventListener("pointermove", onMove);
      document.removeEventListener("click", onAnchor);
      root.classList.remove("lp-js");
    };
  }, []);

  return null;
}
