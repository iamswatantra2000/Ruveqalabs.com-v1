"use client";

import gsap from "gsap";
import { SplitText } from "gsap/SplitText";
import { useEffect } from "react";

gsap.registerPlugin(SplitText);

/** All motion on ruveqalabs.com, in GSAP:
 *  - entrance: starts when the logo intro hands over (html[data-intro] "play" -> "done"),
 *    or at once for returning visitors; the headline arrives word by word out of a blur;
 *  - ambient: the rings turn slowly, a cobalt sphere orbits the inner ring, washes drift,
 *    crosshair marks breathe;
 *  - pointer: the card tilts in 3D and a soft highlight follows the cursor; the background
 *    shifts a little (parallax);
 *  - joined: the sphere pulses and the rings swell once (event "rq:joined").
 *  Under prefers-reduced-motion everything is simply shown, nothing moves. */
export function SiteMotion() {
  useEffect(() => {
    const root = window.document.documentElement;
    const stage = window.document.querySelector<HTMLElement>(".rq-stage");
    if (!stage) return;
    const q = gsap.utils.selector(stage);
    const mm = gsap.matchMedia();
    let observer: MutationObserver | undefined;

    mm.add("(prefers-reduced-motion: reduce)", () => {
      gsap.set(q("[data-anim]"), { autoAlpha: 1 });
    });

    mm.add("(prefers-reduced-motion: no-preference)", (context) => {
      let cancelled = false;

      const build = () => {
        if (cancelled) return;
        // Only the first part splits into words; the gradient accent line moves as one inline piece
        // (splitting inside a background-clip gradient hides the text).
        const title = q("[data-anim=title] [data-anim-words]")[0];
        const split = title ? SplitText.create(title, { type: "words", wordsClass: "rq-word" }) : undefined;
        const shown = { autoAlpha: 1, x: 0, y: 0, scale: 1, filter: "blur(0px)" };

        gsap
          .timeline({ defaults: { ease: "expo.out", duration: 1.1 } })
          .set(q("[data-anim=title]"), { autoAlpha: 1 })
          .fromTo(q("[data-anim=backdrop]"), { autoAlpha: 0 }, { autoAlpha: 1, duration: 1.8, ease: "power2.out" }, 0)
          .fromTo(q(".rq-ring"), { scale: 0.86, autoAlpha: 0, svgOrigin: "0 0" }, { scale: 1, autoAlpha: 1, duration: 1.8, stagger: 0.12 }, 0)
          .fromTo(q("[data-anim=header]"), { y: -14, autoAlpha: 0 }, shown, 0.1)
          .fromTo(q("[data-anim=pill]"), { y: 12, autoAlpha: 0, scale: 0.94 }, shown, 0.2)
          .fromTo(
            split?.words ?? title ?? [],
            { y: 24, autoAlpha: 0, filter: "blur(10px)" },
            { ...shown, duration: 1, stagger: 0.045 },
            0.28,
          )
          .fromTo(q("[data-anim-line]"), { autoAlpha: 0, filter: "blur(10px)" }, { autoAlpha: 1, filter: "blur(0px)", duration: 1 }, 0.46)
          .fromTo(q("[data-anim=lede]"), { y: 16, autoAlpha: 0, filter: "blur(6px)" }, shown, 0.6)
          .fromTo(
            q("[data-anim=card]"),
            { y: 40, autoAlpha: 0, scale: 0.96, rotationX: 8, transformPerspective: 900 },
            { ...shown, rotationX: 0, duration: 1.4 },
            0.72,
          )
          .fromTo(q("[data-anim=footer]"), { autoAlpha: 0 }, { autoAlpha: 1 }, 1.1)
          .add(() => context.add(ambient), 0.4);
      };

      const ambient = () => {
        q(".rq-ring").forEach((ring, i) => {
          gsap.to(ring, { svgOrigin: "0 0", rotation: i % 2 ? -360 : 360, duration: 140 + i * 50, ease: "none", repeat: -1 });
        });
        gsap.to(q("[data-orbit]"), { rotation: 360, svgOrigin: "0 0", duration: 28, ease: "none", repeat: -1 });
        gsap.to(q(".rq-orbit-glow"), { attr: { r: 16 }, opacity: 0.08, duration: 1.8, ease: "sine.inOut", repeat: -1, yoyo: true });
        q(".rq-wash").forEach((wash, i) => {
          gsap.to(wash, {
            x: () => gsap.utils.random(-80, 80),
            y: () => gsap.utils.random(-60, 60),
            scale: () => gsap.utils.random(0.9, 1.15),
            duration: 10 + i * 4,
            ease: "sine.inOut",
            repeat: -1,
            yoyo: true,
            repeatRefresh: true,
          });
        });
        gsap.fromTo(
          q("[data-mark]"),
          { opacity: 0.25 },
          { opacity: 1, duration: 2.2, ease: "sine.inOut", repeat: -1, yoyo: true, stagger: { each: 0.6, from: "random" } },
        );
      };

      // Pointer: 3D card tilt + highlight, and background parallax (mouse only).
      const card = q("[data-anim=card]")[0];
      const tiltX = card ? gsap.quickTo(card, "rotationY", { duration: 0.8, ease: "power3.out" }) : undefined;
      const tiltY = card ? gsap.quickTo(card, "rotationX", { duration: 0.8, ease: "power3.out" }) : undefined;
      const panX = gsap.quickTo(q("[data-parallax]"), "x", { duration: 1.6, ease: "power3.out" });
      const panY = gsap.quickTo(q("[data-parallax]"), "y", { duration: 1.6, ease: "power3.out" });
      if (card) gsap.set(card, { transformPerspective: 900 });

      const onMove = (e: PointerEvent) => {
        if (e.pointerType !== "mouse") return;
        const r = stage.getBoundingClientRect();
        panX(((e.clientX - r.left) / r.width - 0.5) * 50);
        panY(((e.clientY - r.top) / r.height - 0.5) * 36);
        if (!card || !tiltX || !tiltY) return;
        const c = card.getBoundingClientRect();
        const inside = e.clientX >= c.left && e.clientX <= c.right && e.clientY >= c.top && e.clientY <= c.bottom;
        const nx = (e.clientX - c.left) / c.width - 0.5;
        const ny = (e.clientY - c.top) / c.height - 0.5;
        tiltX(inside ? nx * 5 : 0);
        tiltY(inside ? -ny * 5 : 0);
        card.style.setProperty("--cx", `${e.clientX - c.left}px`);
        card.style.setProperty("--cy", `${e.clientY - c.top}px`);
      };

      const onJoined = () => {
        gsap.fromTo(q(".rq-orbit-glow"), { attr: { r: 40 }, opacity: 0.4 }, { attr: { r: 10 }, opacity: 0.18, duration: 1.6, ease: "expo.out" });
        gsap.fromTo(q(".rq-ring > circle"), { strokeWidth: 2 }, { strokeWidth: 1, duration: 1.6, ease: "expo.out", stagger: 0.1 });
      };

      const enter = () => {
        void window.document.fonts.ready.then(() => context.add(build)); // split with the real font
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
      mm.revert();
    };
  }, []);

  return null;
}
