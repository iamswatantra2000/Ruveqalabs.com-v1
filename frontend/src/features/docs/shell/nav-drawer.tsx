"use client";

import { Menu, X } from "lucide-react";
import { usePathname, useSearchParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { DocsNavList } from "./left-nav";
import type { NavModel } from "./nav-model";

/** Floor (D13, Figma 90:906): the left nav becomes a modal drawer behind the menu button.
 *  Native <dialog>: focus trapped, page inert, Esc and the scrim close it, focus returns to the
 *  menu button. `?nav=open` opens it for review. Hidden outside floor density. */
export function NavDrawer({ model }: { model: NavModel }) {
  const params = useSearchParams();
  const pathname = usePathname();
  const [open, setOpen] = useState(params.get("nav") === "open");
  const ref = useRef<HTMLDialogElement>(null);
  const button = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  // Close after navigating (state adjusted during render, not in an effect).
  const [openedOn, setOpenedOn] = useState(pathname);
  if (openedOn !== pathname) {
    setOpenedOn(pathname);
    setOpen(false);
  }

  return (
    <>
      <button
        ref={button}
        type="button"
        aria-label="Open docs menu"
        aria-expanded={open}
        onClick={() => setOpen(true)}
        className="hidden size-12 items-center justify-center rounded-button border border-default text-fg-primary [[data-density=floor]_&]:flex"
      >
        <Menu aria-hidden size={20} strokeWidth={1.5} />
      </button>
      <dialog
        ref={ref}
        aria-label="Docs menu"
        onClose={() => {
          setOpen(false);
          button.current?.focus();
        }}
        onClick={(e) => {
          if (e.target === ref.current) setOpen(false);
        }}
        className="fixed inset-y-0 left-0 m-0 h-dvh max-h-none w-[320px] max-w-[85vw] overflow-y-auto border-r border-default bg-canvas p-0 text-fg-primary shadow-overlay transition-transform duration-slow ease-docs-out backdrop:bg-overlay-scrim starting:-translate-x-full motion-reduce:transition-none"
      >
        <div className="flex items-center justify-between px-4 pt-4">
          <span className="type-docs-floor-strong text-fg-primary">Docs</span>
          <button
            type="button"
            aria-label="Close docs menu"
            onClick={() => setOpen(false)}
            className="flex size-12 items-center justify-center rounded-button text-fg-secondary hover:bg-sunken"
          >
            <X aria-hidden size={20} strokeWidth={1.5} />
          </button>
        </div>
        <nav aria-label="Docs" className="px-3 py-4">
          <DocsNavList model={model} onNavigate={() => setOpen(false)} />
        </nav>
      </dialog>
    </>
  );
}
