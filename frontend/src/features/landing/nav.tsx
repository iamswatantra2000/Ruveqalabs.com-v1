"use client";

import { ArrowRight, ChevronDown, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { DOCS_LINK, NAV_LINKS } from "./content";
import { Arrow, Logo } from "./parts";

/** Fixed glass nav (Figma 32:404 / mobile 42:311):
 *  - glass gets denser after 72 px of scroll;
 *  - scroll-spy marks the section in view (aria-current);
 *  - "Book a demo" is a ghost while the hero CTA is on screen, then becomes the primary
 *    (Signal: one primary per view);
 *  - on mobile the menu is a native <dialog> (focus trap, Esc, backdrop for free);
 *  - signed-in visitors (session cookie, read by the server page) also get a "Docs" link. */
export function Nav({ signedIn = false }: { signedIn?: boolean }) {
  const [scrolled, setScrolled] = useState(false);
  const [active, setActive] = useState<string>("");
  const [heroCtaVisible, setHeroCtaVisible] = useState(true);
  const menu = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 72);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });

    const sections = NAV_LINKS.map((l) => document.getElementById(l.id)).filter((s): s is HTMLElement => !!s && s.tagName !== "SPAN"); // spans are anchor aliases
    const spy = new IntersectionObserver(
      (entries) => {
        for (const e of entries) if (e.isIntersecting) setActive(e.target.id);
      },
      { rootMargin: "-45% 0px -50% 0px" },
    );
    sections.forEach((s) => spy.observe(s));

    // The nav CTA is a ghost whenever another primary is on screen (hero CTA or the CTA band).
    const seen = new Map<Element, boolean>();
    const ctaObs = new IntersectionObserver((entries) => {
      entries.forEach((e) => seen.set(e.target, e.isIntersecting));
      setHeroCtaVisible([...seen.values()].some(Boolean));
    });
    ["hero-cta", "book"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) ctaObs.observe(el);
    });

    return () => {
      window.removeEventListener("scroll", onScroll);
      spy.disconnect();
      ctaObs.disconnect();
    };
  }, []);

  const openMenu = () => {
    menu.current?.showModal();
    setOpen(true);
  };
  const closeMenu = () => menu.current?.close();

  return (
    <>
      <a
        href="#main"
        className="fixed top-3 left-3 z-50 -translate-y-24 rounded-full bg-raised px-4 py-2 text-body font-semibold focus:translate-y-0"
      >
        Skip to content
      </a>
      <header className="fixed inset-x-0 top-3 z-40 px-4 md:top-6">
        <nav
          aria-label="Main"
          data-scrolled={scrolled || undefined}
          className="lp-nav lp-glass mx-auto flex h-14 max-w-[1200px] items-center justify-between rounded-full pr-2 pl-4 md:h-16 md:pr-2.5 md:pl-6"
        >
          <a href="#top" aria-label="Ruveqalabs, back to top" className="rounded-button">
            <Logo />
          </a>

          <ul className="hidden items-center gap-1 lg:flex">
            {NAV_LINKS.map((l) => (
              <li key={l.id}>
                <a href={`#${l.id}`} aria-current={active === l.id || undefined} className="lp-navlink inline-flex items-center gap-1.5 text-body">
                  {l.label}
                  {(l.id === "product" || l.id === "solutions") && <ChevronDown aria-hidden size={14} className="text-fg-muted" />}
                </a>
              </li>
            ))}
            {signedIn ? (
              <li>
                <a href={DOCS_LINK.href} className="lp-navlink inline-flex items-center gap-1.5 text-body">
                  {DOCS_LINK.label}
                </a>
              </li>
            ) : null}
          </ul>

          <div className="flex items-center gap-2">
            <a href="#book" className="lp-navlink hidden text-body font-semibold lg:inline-flex">
              Sign in
            </a>
            <a
              href="#book"
              className={`lp-btn lp-btn-sm ${heroCtaVisible ? "lp-glass lp-btn-glass" : "lp-btn-primary"}`}
            >
              Book a demo <Arrow size={14} />
            </a>
            <button
              ref={trigger}
              type="button"
              onClick={openMenu}
              aria-haspopup="dialog"
              aria-expanded={open}
              aria-controls="lp-menu"
              className="grid size-10 place-items-center rounded-full border border-strong bg-raised lg:hidden"
            >
              <span className="sr-only">Open menu</span>
              <span aria-hidden className="flex flex-col items-center gap-[5px]">
                <span className="h-[1.5px] w-4 rounded bg-fg-primary" />
                <span className="h-[1.5px] w-[11px] rounded bg-fg-primary" />
              </span>
            </button>
          </div>
        </nav>
      </header>

      <dialog
        id="lp-menu"
        ref={menu}
        aria-label="Menu"
        className="lp-menu"
        onClose={() => {
          setOpen(false);
          trigger.current?.focus();
        }}
        onClick={(e) => {
          if (e.target === e.currentTarget) closeMenu(); // click on the backdrop
        }}
      >
        <div className="flex flex-col gap-5 px-5 pt-4 pb-7">
          <div className="flex items-center justify-between pl-3">
            <Logo />
            <button
              type="button"
              onClick={closeMenu}
              className="grid size-10 place-items-center rounded-full border border-strong bg-surface"
            >
              <X aria-hidden size={18} />
              <span className="sr-only">Close menu</span>
            </button>
          </div>
          <ul>
            {NAV_LINKS.map((l) => (
              <li key={l.id}>
                <a
                  href={`#${l.id}`}
                  onClick={closeMenu}
                  className="flex items-center justify-between border-b border-subtle px-3 py-3.5 text-title-2 hover:text-accent-fg"
                >
                  {l.label}
                  <ArrowRight aria-hidden size={16} className="text-fg-muted" />
                </a>
              </li>
            ))}
            {signedIn ? (
              <li>
                <a
                  href={DOCS_LINK.href}
                  className="flex items-center justify-between border-b border-subtle px-3 py-3.5 text-title-2 hover:text-accent-fg"
                >
                  {DOCS_LINK.label}
                  <ArrowRight aria-hidden size={16} className="text-fg-muted" />
                </a>
              </li>
            ) : null}
          </ul>
          <div className="flex flex-col gap-3">
            <a href="#book" onClick={closeMenu} className="lp-btn lp-btn-primary h-12">
              Book a demo <Arrow />
            </a>
            <a href="#book" onClick={closeMenu} className="lp-btn h-12 border border-strong bg-surface text-fg-primary">
              Sign in
            </a>
          </div>
        </div>
      </dialog>
    </>
  );
}
