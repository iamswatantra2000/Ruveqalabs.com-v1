"use client";

import { Play, X } from "lucide-react";
import { useRef } from "react";

/** "See it work": opens the 60 s intro film in a modal player (native <dialog>: focus trap,
 *  Esc and backdrop click close it). The video loads only when opened, starts playing,
 *  and pauses when the dialog closes. */
export function WatchButton() {
  const dialog = useRef<HTMLDialogElement>(null);
  const video = useRef<HTMLVideoElement>(null);

  const open = () => {
    dialog.current?.showModal();
    const v = video.current;
    if (!v) return;
    v.preload = "auto";
    void v.play().catch(() => undefined); // autoplay may be blocked: the controls are there
  };
  const close = () => dialog.current?.close();

  return (
    <>
      <button type="button" onClick={open} aria-haspopup="dialog" className="lp-btn lp-glass lp-btn-glass">
        <span className="grid size-[22px] place-items-center rounded-full bg-default">
          <Play aria-hidden size={10} className="fill-fg-primary" />
        </span>
        See it work
        <span className="text-caption font-medium text-fg-muted">1:00</span>
      </button>

      <dialog
        ref={dialog}
        aria-label="Ruveqalabs intro, 60 seconds"
        className="lp-video"
        onClose={() => video.current?.pause()}
        onClick={(e) => {
          if (e.target === e.currentTarget) close(); // backdrop
        }}
      >
        <div className="relative">
          <video
            ref={video}
            src="/landing/teaser.mp4"
            poster="/landing/teaser-poster.jpg"
            preload="none"
            controls
            playsInline
            className="block aspect-video w-full bg-sunken"
          >
            The intro shows how Ruveqalabs traces suspect parts from MES data and drafts a cited 8D for your engineer to sign.
          </video>
          <button
            type="button"
            onClick={close}
            className="lp-glass absolute top-3 right-3 grid size-10 place-items-center rounded-full text-fg-primary"
          >
            <X aria-hidden size={18} />
            <span className="sr-only">Close video</span>
          </button>
        </div>
      </dialog>
    </>
  );
}
