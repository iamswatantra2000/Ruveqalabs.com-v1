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
 *  Used by in-page links here and by product-tabs.tsx. */
export function scrollToTarget(target: string | Element, smooth = true) {
  const el = typeof target === "string" ? document.querySelector(target) : target;
  if (!el) return;
  const smoother = ScrollSmoother.get();
  if (smoother) smoother.scrollTo(el, smooth, `top ${NAV_OFFSET}px`);
  else el.scrollIntoView({ behavior: smooth ? "smooth" : "auto" });
}

/** All motion on the landing page, easing cubic-bezier(0.2, 0, 0, 1):
 *  - hero: the line photo develops (wipe + settle), the headline words blur in and the
 *    underline draws; then the vision window plays the product in 4 beats — scan (beam +
 *    frame counter), detect (brackets snap, label decodes, count runs to 529), trace (a line
 *    runs from the defect to the AI root cause), sign (approval pops) — and keeps scanning;
 *  - pointer depth on hero layers ([data-depth]) and a tilt on the vision window;
 *  - magnetic primary buttons ([data-magnetic]);
 *  - sections rise once as they enter; the footer wordmark rises from a mask;
 *  - cursor spotlight on cards (fine pointers only); drift pauses when the hero is off screen;
 *  - smooth scrolling: GSAP ScrollSmoother (#smooth-wrapper / #smooth-content), smooth: 1.1,
 *    data-speed / data-lag effects on; native scrolling on touch and under reduced motion.
 *    In-page "#…" links scroll smoothly to their section, below the fixed nav.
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

      // ---- Hero: photo in, headline, then the story: scan → detect → trace → sign. ----------
      const steps = q("[data-lp-step]");
      const step = (i: number) => () => steps.forEach((el, k) => el.toggleAttribute("data-on", k <= i));
      const scan = q("[data-lp-stage] [data-lp-scan]");
      const box = q("[data-lp-stage] [data-lp-box]");
      const tag = q("[data-lp-stage] [data-lp-tag]");
      const scramble = q("[data-lp-stage] [data-lp-scramble]");
      const frames = q("[data-lp-stage] [data-lp-frames]")[0];
      const count = q("[data-lp-stage] [data-lp-count]")[0];
      const trace = q("[data-lp-trace]");
      const traceDot = q("[data-lp-trace-dot]");
      const [kpi, pill, cause] = q("[data-lp-stage] > [data-lp=float]:not(:first-of-type)");
      const vision = q("[data-lp-stage] > [data-lp=float]")[0];

      gsap.set([box, tag, kpi, pill, cause].flat().filter(Boolean), { autoAlpha: 0 });
      gsap.set(trace, { drawSVG: "0%" });
      gsap.set(traceDot, { autoAlpha: 0 });
      gsap.set(q("[data-lp-underline]"), { drawSVG: "0%" });
      steps.forEach((el) => el.removeAttribute("data-on"));
      const counter = { n: 0 };
      const frameCounter = { n: 380 };

      const heroTl = gsap
        .timeline({ paused: true, defaults: { ease: signal, duration: 0.4 } })
        // The line photo develops: wipe left → right while settling from a slight zoom.
        .fromTo(q("[data-lp=art]"), { clipPath: "inset(0 100% 0 0)", scale: 1.08 }, { clipPath: "inset(0 0% 0 0)", scale: 1, duration: 1.4, ease: "power3.inOut" }, 0)
        .fromTo(split?.words ?? [], { y: 10, autoAlpha: 0, filter: "blur(8px)" }, { y: 0, autoAlpha: 1, filter: "blur(0px)", stagger: 0.04 }, 0.1)
        .fromTo(q("[data-lp-line]"), { y: 10, autoAlpha: 0, filter: "blur(8px)" }, { y: 0, autoAlpha: 1, filter: "blur(0px)" }, 0.22)
        .to(q("[data-lp-underline]"), { drawSVG: "100%", duration: 0.9, ease: "power2.inOut" }, 0.55)
        .fromTo(heroRise, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.08, duration: 0.6 }, 0.35)
        // The vision window swings up into place.
        .fromTo(vision ?? [], { y: 60, rotationX: 18, autoAlpha: 0, transformPerspective: 1000 }, { y: 0, rotationX: 0, autoAlpha: 1, duration: 1, ease: "expo.out" }, 0.6)
        // 1. Scan.
        .call(step(0), [], 1.2)
        .fromTo(scan, { autoAlpha: 1, yPercent: -110 }, { yPercent: 300, duration: 1.1, ease: "none" }, 1.2)
        .to(frameCounter, { n: 417, duration: 1.1, ease: "none", onUpdate: () => frames && (frames.textContent = String(Math.round(frameCounter.n)).padStart(4, "0")) }, 1.2)
        .to(scan, { autoAlpha: 0, duration: 0.25 }, 2.2)
        // 2. Detect: brackets snap on, the label decodes, the count runs up.
        .call(step(1), [], 2.15)
        .fromTo(box, { autoAlpha: 0, scale: 1.35 }, { autoAlpha: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)" }, 2.15)
        .fromTo(tag, { autoAlpha: 0, y: 6 }, { autoAlpha: 1, y: 0, duration: 0.3 }, 2.3)
        .to(scramble, { duration: 0.9, scrambleText: { text: "Edge defect · part 0417", chars: "01ABCDEF#·", speed: 0.6 } }, 2.3)
        .fromTo(kpi ?? [], { autoAlpha: 0, y: 14, scale: 0.94 }, { autoAlpha: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)" }, 2.45)
        .fromTo(counter, { n: 0 }, { n: 529, duration: 1.1, ease: "power2.out", onUpdate: () => count && (count.textContent = Math.round(counter.n).toLocaleString("en-US")) }, 2.45)
        // 3. Trace: the line runs from the defect to the root cause.
        .call(step(2), [], 3.1)
        .to(trace, { drawSVG: "100%", duration: 0.9, ease: "power2.inOut" }, 3.1)
        .set(traceDot, { autoAlpha: 1 }, 3.1)
        .to(traceDot, { duration: 0.9, ease: "power2.inOut", motionPath: { path: trace[0] as unknown as SVGPathElement, align: trace[0] as unknown as SVGPathElement, alignOrigin: [0.5, 0.5] } }, 3.1)
        .fromTo(cause ?? [], { autoAlpha: 0, y: 20, filter: "blur(6px)" }, { autoAlpha: 1, y: 0, filter: "blur(0px)", duration: 0.6 }, 3.75)
        // 4. Sign.
        .call(step(3), [], 4.4)
        .fromTo(pill ?? [], { autoAlpha: 0, scale: 0.7, y: 8 }, { autoAlpha: 1, scale: 1, y: 0, duration: 0.55, ease: "back.out(2.4)" }, 4.4)
        // Idle: the camera keeps scanning, quietly.
        .call(() => idle.play(), [], 5.2);

      const idle = gsap
        .timeline({ paused: true, repeat: -1, repeatDelay: 3.5 })
        .fromTo(scan, { autoAlpha: 0.7, yPercent: -110 }, { yPercent: 300, duration: 1.6, ease: "none" })
        .to(scan, { autoAlpha: 0, duration: 0.3 }, "-=0.3")
        .fromTo(q("[data-lp-stage] .lp-box-dot"), { scale: 1 }, { scale: 1.8, yoyo: true, repeat: 1, duration: 0.3 }, "<");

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

      // As the hero leaves, the photo sinks and the stage lifts (scrubbed, small).
      gsap.to(q("#top [data-lp=art]")[0] ?? [], { yPercent: 8, ease: "none", scrollTrigger: { trigger: "#top", start: "top top", end: "bottom top", scrub: 0.3 } });
      gsap.to(q("[data-lp-stage]")[0] ?? [], { yPercent: -10, ease: "none", scrollTrigger: { trigger: "#top", start: "top top", end: "bottom top", scrub: 0.3 } });

      // Pointer depth: layers with data-depth follow the pointer by that many px; the vision
      // window tilts toward it. Fine pointers only.
      const heroEl = q("#top")[0];
      const fineHover = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
      let onHeroMove: ((ev: Event) => void) | undefined;
      let onHeroLeave: (() => void) | undefined;
      if (heroEl && fineHover) {
        const layers = q("#top [data-depth]").map((el) => ({
          d: Number(el.dataset.depth),
          x: gsap.quickTo(el, "x", { duration: 0.8, ease: "power3.out" }),
          y: gsap.quickTo(el, "y", { duration: 0.8, ease: "power3.out" }),
        }));
        const tilt = q("#top .lp-tilt")[0];
        const rx = tilt ? gsap.quickTo(tilt, "rotationX", { duration: 0.8, ease: "power3.out" }) : undefined;
        const ry = tilt ? gsap.quickTo(tilt, "rotationY", { duration: 0.8, ease: "power3.out" }) : undefined;
        if (tilt) gsap.set(tilt, { transformPerspective: 1000 });
        onHeroMove = (ev) => {
          const e = ev as PointerEvent;
          const r = heroEl.getBoundingClientRect();
          const nx = ((e.clientX - r.left) / r.width) * 2 - 1;
          const ny = ((e.clientY - r.top) / r.height) * 2 - 1;
          layers.forEach((l) => {
            l.x(nx * l.d);
            l.y(ny * l.d * 0.6);
          });
          rx?.(-ny * 5);
          ry?.(nx * 7);
        };
        onHeroLeave = () => {
          layers.forEach((l) => {
            l.x(0);
            l.y(0);
          });
          rx?.(0);
          ry?.(0);
        };
        heroEl.addEventListener("pointermove", onHeroMove, { passive: true });
        heroEl.addEventListener("pointerleave", onHeroLeave);
      }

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
        if (heroEl && onHeroMove) heroEl.removeEventListener("pointermove", onHeroMove);
        if (heroEl && onHeroLeave) heroEl.removeEventListener("pointerleave", onHeroLeave);
        magnets.forEach(({ el, move, leave }) => {
          el.removeEventListener("pointermove", move);
          el.removeEventListener("pointerleave", leave);
        });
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
      document.removeEventListener("click", onAnchor);
      root.classList.remove("lp-js");
    };
  }, []);

  return null;
}
