"use client";

import { ArrowRight, ChevronDown, X } from "lucide-react";
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";

import {
  DOCS,
  HELP,
  NAV_GROUPS,
  type NavGroupId,
  PRODUCTS,
  SOLUTIONS,
  type MenuItem,
  type DocItem,
} from "./content";
import { DOCS_LIVE } from "@/lib/docs-live";

import { Arrow, Glyph, Go, Logo, StatusTag } from "./parts";

/** Fixed glass nav with four mega menus: Products, Solutions, Docs, Help.
 *  - Desktop: each group is a disclosure button (aria-expanded). It opens on click, and on hover
 *    for fine pointers (short delays so a diagonal mouse path doesn't flicker). Esc, a click
 *    outside, or choosing a link closes it. One panel open at a time.
 *  - Mobile: a native <dialog> (focus trap, Esc, backdrop) with one accordion per group.
 *  - Glass gets denser after 72 px of scroll; "Book a demo" is a ghost while another primary
 *    is on screen (Signal: one primary per view).
 *  - "About" is a page link (/about). On other pages (base="/"), section anchors become "/#…". */
const Base = createContext("");
/** True while the app is open (not site-only mode): the nav then shows "Sign in". */
const AppOpen = createContext(false);
/** "#faq" on the home page, "/#faq" elsewhere. */
function useAt() {
  const base = useContext(Base);
  return (href: string) =>
    base && href.startsWith("#") ? `${base}${href}` : href;
}

/** Where each product card lands when the app is open: sign-in (skipped if already signed in),
 *  then straight into that tool. Products not built yet land on the Quality hub, which lists them
 *  as "Coming next". While site-only, cards keep pointing at the landing page's #products. */
const APP_ROUTE: Record<string, string> = { "ncr-8d": "/home" };
function useProducts(): MenuItem[] {
  const appOpen = useContext(AppOpen);
  if (!appOpen) return PRODUCTS;
  return PRODUCTS.map((p) => ({ ...p, href: `/sign-in?next=${encodeURIComponent(APP_ROUTE[p.id] ?? "/quality")}` }));
}

export function Nav({ base = "", appOpen = false }: { base?: "" | "/"; appOpen?: boolean }) {
  return (
    <Base.Provider value={base}>
      <AppOpen.Provider value={appOpen}>
        <NavBar />
      </AppOpen.Provider>
    </Base.Provider>
  );
}

function NavBar() {
  const at = useAt();
  const appOpen = useContext(AppOpen);
  const products = useProducts();
  const [scrolled, setScrolled] = useState(false);
  const [ctaVisible, setCtaVisible] = useState(true);
  const [openId, setOpenId] = useState<NavGroupId | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const menu = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const bar = useRef<HTMLElement>(null);
  const hoverTimer = useRef<number | undefined>(undefined);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 72);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });

    const seen = new Map<Element, boolean>();
    const ctaObs = new IntersectionObserver((entries) => {
      entries.forEach((e) => seen.set(e.target, e.isIntersecting));
      setCtaVisible([...seen.values()].some(Boolean));
    });
    ["hero-cta", "book"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) ctaObs.observe(el);
    });
    return () => {
      window.removeEventListener("scroll", onScroll);
      ctaObs.disconnect();
    };
  }, []);

  // Esc and click outside close the open panel.
  useEffect(() => {
    if (!openId) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      document.getElementById(`lp-mm-btn-${openId}`)?.focus();
      setOpenId(null);
    };
    const onDown = (e: PointerEvent) => {
      if (bar.current && !bar.current.contains(e.target as Node))
        setOpenId(null);
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("pointerdown", onDown);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("pointerdown", onDown);
    };
  }, [openId]);

  const fine = () =>
    typeof window !== "undefined" &&
    window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const hoverOpen = useCallback((id: NavGroupId) => {
    if (!fine()) return;
    window.clearTimeout(hoverTimer.current);
    hoverTimer.current = window.setTimeout(() => setOpenId(id), 90);
  }, []);
  const hoverClose = useCallback(() => {
    if (!fine()) return;
    window.clearTimeout(hoverTimer.current);
    hoverTimer.current = window.setTimeout(() => setOpenId(null), 160);
  }, []);
  const keep = () => window.clearTimeout(hoverTimer.current);
  const close = () => setOpenId(null);

  const openMenu = () => {
    menu.current?.showModal();
    setMenuOpen(true);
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
      <header
        ref={bar}
        className="fixed inset-x-0 top-3 z-40 px-4 md:top-6"
        onPointerLeave={hoverClose}
        onPointerEnter={keep}
      >
        <nav
          aria-label="Main"
          data-scrolled={scrolled || openId ? true : undefined}
          className="lp-nav lp-glass relative mx-auto flex h-14 max-w-[1200px] items-center justify-between rounded-full pr-2 pl-4 md:h-16 md:pr-2.5 md:pl-6"
        >
          <Go
            href={at("#top")}
            aria-label="Ruveqalabs, home"
            className="rounded-button"
            onClick={close}
          >
            <Logo />
          </Go>

          <ul className="hidden items-center gap-1 lg:flex">
            {NAV_GROUPS.map((g) => {
              const isOpen = openId === g.id;
              if (g.id === "docs" && !DOCS_LIVE) {
                return (
                  <li key={g.id} onPointerEnter={hoverClose}>
                    <SoonButton label={g.label} />
                  </li>
                );
              }
              return (
                <li key={g.id} onPointerEnter={() => hoverOpen(g.id)}>
                  <button
                    id={`lp-mm-btn-${g.id}`}
                    type="button"
                    aria-expanded={isOpen}
                    aria-controls={`lp-mm-${g.id}`}
                    onClick={() => setOpenId(isOpen ? null : g.id)}
                    className="lp-navlink inline-flex items-center gap-1.5 text-body"
                    data-open={isOpen || undefined}
                  >
                    {g.label}
                    <ChevronDown
                      aria-hidden
                      size={14}
                      className="lp-chev text-fg-muted"
                    />
                  </button>
                </li>
              );
            })}
            <li>
              <Go
                href="/about"
                onClick={close}
                aria-current={useContext(Base) === "/" ? "page" : undefined}
                className="lp-navlink inline-flex items-center text-body"
              >
                About
              </Go>
            </li>
          </ul>

          <div className="flex items-center gap-2">
            {appOpen && (
              // Desktop and tablet only: the app is not built for phones (factory rule).
              <Go href="/sign-in" className="lp-btn lp-btn-sm lp-btn-ghost hidden md:inline-flex">
                Sign in
              </Go>
            )}
            <Go
              href={at("#book")}
              onClick={close}
              className={`lp-btn lp-btn-sm ${
                ctaVisible ? "lp-glass lp-btn-glass" : "lp-btn-primary"
              }`}
            >
              Book a demo <Arrow size={14} />
            </Go>
            <button
              ref={trigger}
              type="button"
              onClick={openMenu}
              aria-haspopup="dialog"
              aria-expanded={menuOpen}
              aria-controls="lp-menu"
              className="grid size-10 place-items-center rounded-full border border-strong bg-raised lg:hidden"
            >
              <span className="sr-only">Open menu</span>
              <span
                aria-hidden
                className="flex flex-col items-center gap-[5px]"
              >
                <span className="h-[1.5px] w-4 rounded bg-fg-primary" />
                <span className="h-[1.5px] w-[11px] rounded bg-fg-primary" />
              </span>
            </button>
          </div>

          {/* Desktop panels. Always rendered (hidden when closed) so aria-controls resolves. */}
          {NAV_GROUPS.map((g) => (
            <div
              key={g.id}
              id={`lp-mm-${g.id}`}
              role="region"
              aria-label={g.label}
              hidden={openId !== g.id}
              className={`lp-mega absolute inset-x-0 top-[calc(100%+10px)] hidden justify-center ${
                openId === g.id ? "lg:flex" : ""
              }`}
            >
              <Panel id={g.id} onPick={close} />
            </div>
          ))}
        </nav>
      </header>

      <dialog
        id="lp-menu"
        ref={menu}
        aria-label="Menu"
        className="lp-menu"
        onClose={() => {
          setMenuOpen(false);
          trigger.current?.focus();
        }}
        onClick={(e) => {
          if (e.target === e.currentTarget) closeMenu();
        }}
      >
        <div className="flex max-h-[calc(100dvh-24px)] flex-col gap-5 overflow-y-auto px-5 pt-4 pb-7">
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
          <div>
            {NAV_GROUPS.map((g) =>
              g.id === "docs" && !DOCS_LIVE ? (
                <div
                  key={g.id}
                  aria-disabled="true"
                  className="flex items-center justify-between border-b border-subtle px-3 py-3.5 text-title-2 text-fg-muted"
                >
                  {g.label}
                  <StatusTag status="Soon" />
                </div>
              ) : (
                <details
                  key={g.id}
                  className="lp-acc group border-b border-subtle"
                >
                  <summary className="flex cursor-pointer list-none items-center justify-between px-3 py-3.5 text-title-2">
                    {g.label}
                    <ChevronDown
                      aria-hidden
                      size={18}
                      className="text-fg-muted transition-transform group-open:rotate-180"
                    />
                  </summary>
                  <ul className="flex flex-col gap-1 pb-3">
                    {itemsFor(g.id, products).map((it) => (
                      <li key={it.id}>
                        <MobileLink item={it} onPick={closeMenu} />
                      </li>
                    ))}
                  </ul>
                </details>
              )
            )}
            <Go
              href="/about"
              onClick={closeMenu}
              className="flex items-center justify-between border-b border-subtle px-3 py-3.5 text-title-2"
            >
              About
              <ArrowRight aria-hidden size={18} className="text-fg-muted" />
            </Go>
          </div>
          <div className="flex flex-col gap-3">
            <Go
              href={at("#book")}
              onClick={closeMenu}
              className="lp-btn lp-btn-primary h-12"
            >
              Book a demo <Arrow />
            </Go>
          </div>
        </div>
      </dialog>
    </>
  );
}

function itemsFor(id: NavGroupId, products: MenuItem[]): (MenuItem | DocItem)[] {
  return { products, solutions: SOLUTIONS, docs: DOCS, help: HELP }[
    id
  ];
}

/** One row in a panel: icon tile, title (+ status), one line. Items without href are "Soon". */
function Row({
  item,
  onPick,
}: {
  item: MenuItem | DocItem;
  onPick: () => void;
}) {
  const at = useAt();
  const { Icon } = item;
  const status = "status" in item ? item.status : undefined;
  const inner = (
    <>
      <Glyph icon={Icon} tone={item.tone} size="sm" />
      <span className="flex min-w-0 flex-col gap-0.5">
        <span className="flex items-center gap-2 text-body font-semibold text-fg-primary">
          {item.title}
          {status && status !== "Pilot" ? <StatusTag status={status} /> : null}
          {!item.href ? <StatusTag status="Soon" /> : null}
        </span>
        <span className="text-body-sm text-fg-muted">{item.body}</span>
      </span>
    </>
  );
  if (!item.href) {
    return (
      <div className="flex items-start gap-3 rounded-2xl p-3 opacity-70">
        {inner}
      </div>
    );
  }
  return (
    <Go
      href={at(item.href)}
      onClick={onPick}
      className="lp-mm-row flex items-start gap-3 rounded-2xl p-3"
    >
      {inner}
    </Go>
  );
}

function MobileLink({
  item,
  onPick,
}: {
  item: MenuItem | DocItem;
  onPick: () => void;
}) {
  const at = useAt();
  const { Icon } = item;
  const cls = "flex items-center gap-3 rounded-xl px-3 py-2.5";
  const body = (
    <>
      <Icon
        aria-hidden
        size={20}
        weight="duotone"
        className={`shrink-0 ${
          item.tone === "ai" ? "text-ai-fg" : "text-accent-fg"
        }`}
      />
      <span className="flex-1 text-body text-fg-primary">{item.title}</span>
      {item.href ? (
        <ArrowRight aria-hidden size={15} className="text-fg-muted" />
      ) : (
        <StatusTag status="Soon" />
      )}
    </>
  );
  return item.href ? (
    <Go
      href={at(item.href)}
      onClick={onPick}
      className={`${cls} hover:bg-sunken`}
    >
      {body}
    </Go>
  ) : (
    <div className={`${cls} opacity-70`}>{body}</div>
  );
}

function Panel({ id, onPick }: { id: NavGroupId; onPick: () => void }) {
  const at = useAt();
  const products = useProducts();
  if (id === "products") {
    return (
      <div className="lp-glass-solid grid w-[880px] grid-cols-[1fr_260px] gap-2 rounded-3xl p-2 shadow-[var(--shadow-overlay)]">
        <div className="p-2">
          <p className="lp-eyebrow px-3 pt-2 pb-1 text-fg-muted">
            Quality suite
          </p>
          <ul className="grid grid-cols-2 gap-1">
            {products.map((p) => (
              <li key={p.id}>
                <Row item={p} onPick={onPick} />
              </li>
            ))}
          </ul>
        </div>
        <Go
          href={at("#book")}
          onClick={onPick}
          className="lp-mm-feature flex flex-col justify-end gap-2 rounded-[20px] border border-strong p-5"
        >
          <span className="lp-eyebrow text-accent-fg">Open for pilots</span>
          <span className="lp-h4 text-fg-primary">NCRs and 8D reports</span>
          <span className="text-body-sm text-fg-secondary">
            From a defect to a signed 8D, every claim tied to its MES record.
          </span>
          <span className="mt-2 inline-flex items-center gap-1.5 text-body-sm font-semibold text-accent-fg">
            Book a demo <Arrow size={13} />
          </span>
        </Go>
      </div>
    );
  }
  if (id === "solutions") {
    return (
      <div className="lp-glass-solid w-[760px] rounded-3xl p-4 shadow-[var(--shadow-overlay)]">
        <p className="lp-eyebrow px-3 pt-1 pb-1 text-fg-muted">Solutions</p>
        <ul className="grid grid-cols-2 gap-1">
          {SOLUTIONS.map((s) => (
            <li key={s.id}>
              <Row item={s} onPick={onPick} />
            </li>
          ))}
        </ul>
      </div>
    );
  }
  const items = id === "docs" ? DOCS : HELP;
  return (
    <div className="lp-glass-solid w-[440px] rounded-3xl p-3 shadow-[var(--shadow-overlay)]">
      <ul className="flex flex-col gap-0.5">
        {items.map((d) => (
          <li key={d.id}>
            <Row item={d} onPick={onPick} />
          </li>
        ))}
      </ul>
      {id === "docs" && DOCS_LIVE ? (
        <Go
          href="/docs"
          onClick={onPick}
          className="mt-1 flex items-center justify-between rounded-2xl border-t border-subtle px-3 pt-3 pb-1 text-body-sm font-semibold text-accent-fg"
        >
          Browse all docs <Arrow size={13} />
        </Go>
      ) : null}
    </div>
  );
}

/** Docs before launch: looks like the other menu items, but a click, hover or focus shows a
 *  "Coming soon" tooltip instead of opening anything. */
function SoonButton({ label }: { label: string }) {
  const [show, setShow] = useState(false);
  const timer = useRef<number | undefined>(undefined);
  const flash = () => {
    setShow(true);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setShow(false), 1800);
  };
  useEffect(() => () => window.clearTimeout(timer.current), []);
  return (
    <span
      className="relative inline-flex"
      onPointerEnter={() => setShow(true)}
      onPointerLeave={() => setShow(false)}
    >
      <button
        type="button"
        aria-describedby="lp-docs-soon"
        aria-disabled="true"
        onClick={flash}
        onFocus={() => setShow(true)}
        onBlur={() => setShow(false)}
        onKeyDown={(e) => e.key === "Escape" && setShow(false)}
        className="lp-navlink inline-flex cursor-default items-center gap-1.5 text-body"
      >
        {label}
      </button>
      <span
        id="lp-docs-soon"
        role="tooltip"
        data-show={show || undefined}
        className="lp-soon-tip pointer-events-none absolute top-[calc(100%+12px)] left-1/2 z-50 rounded-full border border-strong bg-raised px-3 py-1.5 text-body-sm font-medium whitespace-nowrap text-fg-primary shadow-[var(--shadow-overlay)]"
      >
        Coming soon
      </span>
    </span>
  );
}
