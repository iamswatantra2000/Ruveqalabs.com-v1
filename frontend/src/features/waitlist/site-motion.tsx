"use client";

import gsap from "gsap";
import { SplitText } from "gsap/SplitText";
import { useEffect } from "react";

gsap.registerPlugin(SplitText);

/** All motion on ruveqalabs.com, in GSAP:
 *  - entrance: starts when the logo intro hands over (html[data-intro] "play" -> "done"),
 *    or at once for returning visitors;
 *  - ambient: the cobalt glows drift, a pulse runs along the evidence line;
 *  - pointer: a spotlight follows the cursor, the background shifts with it (parallax), and the
 *    primary button leans toward the cursor;
 *  - joined: the evidence line flares when someone joins (event "rq:joined").
 *  Under prefers-reduced-motion everything is simply shown, nothing moves. */
export function SiteMotion() {
  useEffect(() => {
    const root = window.document.documentElement;
    const stage = window.document.querySelector<HTMLElement>(".rq-stage");
    if (!stage) return;
    const q = gsap.utils.selector(stage);
    const mm = gsap.matchMedia();
    let observer: MutationObserver | undefined;
    let split: SplitText | undefined;

    mm.add("(prefers-reduced-motion: reduce)", () => {
      gsap.set(q("[data-anim]"), { autoAlpha: 1 });
      gsap.set(q(".rq-trace"), { strokeDashoffset: 0 });
    });

    mm.add("(prefers-reduced-motion: no-preference)", (context) => {
      let cancelled = false;
      // Built after fonts load, so it is added to the context explicitly: a re-run or unmount
      // reverts it with everything else instead of leaving a stale timeline behind.
      const build = () => {
        if (cancelled) return;
        const title = q("[data-anim=title]")[0];
        if (title) split = SplitText.create(title, { type: "lines", mask: "lines", linesClass: "rq-line" });

        const tl = gsap.timeline({ defaults: { ease: "expo.out", duration: 1.2 } });
        const shown = { autoAlpha: 1, x: 0, y: 0, scale: 1 };
        tl.set(q("[data-anim=title]"), { autoAlpha: 1 })
          .fromTo(q("[data-anim=aurora]"), { autoAlpha: 0, scale: 1.12 }, { ...shown, duration: 2.4, ease: "power2.out" }, 0)
          .fromTo(q("[data-anim=header]"), { y: -18, autoAlpha: 0 }, shown, 0.1)
          .fromTo(q("[data-anim=pill]"), { y: 14, autoAlpha: 0, scale: 0.96 }, shown, 0.2)
          .fromTo(split?.lines ?? title ?? [], { yPercent: 115 }, { yPercent: 0, duration: 1.3, stagger: 0.09 }, 0.28)
          .fromTo(q("[data-anim=lede]"), { y: 18, autoAlpha: 0, filter: "blur(6px)" }, { ...shown, filter: "blur(0px)" }, 0.55)
          .fromTo(q("[data-anim=form]"), { y: 24, autoAlpha: 0, scale: 0.97 }, shown, 0.7)
          .fromTo(q("[data-anim=footer]"), { autoAlpha: 0 }, { autoAlpha: 1 }, 0.9)
          .fromTo(q(".rq-noisy .rq-trace"), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 2.2, ease: "power3.out", stagger: 0.07 }, 0.3)
          .fromTo(q(".rq-evidence"), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.6, ease: "power2.inOut" }, 1.1)
          .add(() => context.add(ambient), 1.8);
      };
      const enter = () => {
        void window.document.fonts.ready.then(() => context.add(build)); // split lines with the real font
      };

      const ambient = () => {
        gsap.utils.toArray<HTMLElement>(q(".rq-blob")).forEach((blob, i) => {
          gsap.to(blob, {
            x: () => gsap.utils.random(-70, 70),
            y: () => gsap.utils.random(-50, 50),
            scale: () => gsap.utils.random(0.9, 1.12),
            duration: 9 + i * 3,
            ease: "sine.inOut",
            repeat: -1,
            yoyo: true,
            repeatRefresh: true,
          });
        });
        gsap.fromTo(
          q(".rq-pulse"),
          { strokeDashoffset: 0.08, opacity: 1 },
          { strokeDashoffset: -1, duration: 5.5, ease: "none", repeat: -1, repeatDelay: 1.5 },
        );
      };

      // Pointer: spotlight, a little parallax, and a magnetic primary button.
      const spot = { x: stage.clientWidth / 2, y: stage.clientHeight * 0.4 };
      const paint = () => {
        stage.style.setProperty("--mx", `${spot.x}px`);
        stage.style.setProperty("--my", `${spot.y}px`);
      };
      const spotX = gsap.quickTo(spot, "x", { duration: 0.6, ease: "power3.out", onUpdate: paint });
      const spotY = gsap.quickTo(spot, "y", { duration: 0.6, ease: "power3.out" });
      const fieldX = gsap.quickTo(q("[data-field]"), "x", { duration: 1.2, ease: "power3.out" });
      const auroraX = gsap.quickTo(q("[data-parallax]"), "x", { duration: 1.6, ease: "power3.out" });
      const auroraY = gsap.quickTo(q("[data-parallax]"), "y", { duration: 1.6, ease: "power3.out" });
      paint();

      const onMove = (e: PointerEvent) => {
        if (e.pointerType !== "mouse") return;
        const r = stage.getBoundingClientRect();
        const nx = (e.clientX - r.left) / r.width - 0.5;
        const ny = (e.clientY - r.top) / r.height - 0.5;
        spotY(e.clientY - r.top);
        spotX(e.clientX - r.left);
        fieldX(nx * -18);
        auroraX(nx * 40);
        auroraY(ny * 30);

        const magnet = stage.querySelector<HTMLElement>("[data-magnetic]");
        if (!magnet) return;
        const b = magnet.getBoundingClientRect();
        const dx = e.clientX - (b.left + b.width / 2);
        const dy = e.clientY - (b.top + b.height / 2);
        const near = Math.hypot(dx, dy) < 140;
        gsap.to(magnet, { x: near ? dx * 0.18 : 0, y: near ? dy * 0.25 : 0, duration: 0.5, ease: "power3.out", overwrite: "auto" });
      };

      const onJoined = () => {
        gsap.fromTo(q(".rq-evidence"), { strokeWidth: 5 }, { strokeWidth: 1.5, duration: 1.6, ease: "expo.out" });
        gsap.fromTo(q(".rq-blob-a"), { scale: 1.25 }, { scale: 1, duration: 2.2, ease: "expo.out" });
      };

      stage.addEventListener("pointermove", onMove);
      window.addEventListener("rq:joined", onJoined);

      if (root.dataset.intro === "play") {
        observer = new MutationObserver(() => {
          if (root.dataset.intro !== "play") {
            observer?.disconnect();
            enter();
          }
        });
        observer.observe(root, { attributes: true, attributeFilter: ["data-intro"] });
      } else {
        enter();
      }

      return () => {
        cancelled = true;
        stage.removeEventListener("pointermove", onMove);
        window.removeEventListener("rq:joined", onJoined);
      };
    });

    return () => {
      observer?.disconnect();
      split?.revert();
      mm.revert();
    };
  }, []);

  return null;
}
