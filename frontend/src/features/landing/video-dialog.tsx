"use client";

import { Play, X } from "lucide-react";
import { useRef } from "react";

type Film = { src: string; poster?: string; label: string; fallback: string };

const INTRO: Film = {
  src: "/landing/teaser.mp4",
  poster: "/landing/teaser-poster.jpg",
  label: "Ruveqalabs intro, 60 seconds",
  fallback: "The intro shows how Ruveqalabs traces suspect parts from MES data and drafts a cited 8D for your engineer to sign.",
};

/** A button that opens a film in a modal player (native <dialog>: focus trap, Esc and backdrop
 *  click close it). The video loads only when opened, starts playing, and pauses on close. */
function VideoDialogButton({ film, className, children }: { film: Film; className: string; children: React.ReactNode }) {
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
      <button type="button" onClick={open} aria-haspopup="dialog" className={className}>
        {children}
      </button>

      <dialog
        ref={dialog}
        aria-label={film.label}
        className="lp-video"
        onClose={() => video.current?.pause()}
        onClick={(e) => {
          if (e.target === e.currentTarget) close(); // backdrop
        }}
      >
        <div className="relative">
          <video ref={video} src={film.src} poster={film.poster || undefined} preload="none" controls playsInline className="block aspect-video w-full bg-sunken">
            {film.fallback}
          </video>
          <button type="button" onClick={close} className="lp-glass absolute top-3 right-3 grid size-10 place-items-center rounded-full text-fg-primary">
            <X aria-hidden size={18} />
            <span className="sr-only">Close video</span>
          </button>
        </div>
      </dialog>
    </>
  );
}

/** Hero "See it work": the 60 s intro film. */
export function WatchButton({ className = "" }: { className?: string }) {
  return (
    <VideoDialogButton film={INTRO} className={`lp-btn lp-glass lp-btn-glass lp-btn-watch ${className}`}>
      <span className="lp-play grid size-9 place-items-center rounded-full">
        <Play aria-hidden size={13} className="fill-fg-primary text-fg-primary" />
      </span>
      See it work
      <span className="font-mono text-[11.5px] font-normal text-fg-muted">1:00</span>
    </VideoDialogButton>
  );
}

/** Quality agent "Watch the agent". Renders nothing until a video src is set in content.ts. */
export function AgentVideoButton({ src, poster, label, children }: { src: string; poster?: string; label: string; children: React.ReactNode }) {
  if (!src) return null;
  return (
    <VideoDialogButton film={{ src, poster, label, fallback: label }} className="lp-btn lp-btn-primary w-full sm:w-fit">
      <Play aria-hidden size={14} className="fill-fg-on-accent" />
      {children}
    </VideoDialogButton>
  );
}
