import { PageTransition } from "./page-transition";
import { Tracer } from "@/features/ask/tracer";

/** The one loader: a turning ball of dots with rings spreading from it, and what we are waiting
 *  for. It comes in after a moment, so a quick load never flashes it. The rings are plain CSS and
 *  move before any script has loaded. `ai`: the assistant is at work (violet is only its). */
export function Loader({ text = "Loading", size = "card", ai = false }: { text?: string; size?: "page" | "card"; ai?: boolean }) {
  return (
    <div role="status" data-size={size} data-ai={ai || undefined} className="ld">
      <span aria-hidden className="ld-ball">
        <i />
        <i />
        <Tracer size="large" px={size === "page" ? 104 : 64} busy plain={!ai} />
      </span>
      <span className="ld-text">{text}</span>
    </div>
  );
}

/** The same ball, small, beside the words of a button or a line that is busy. */
export function Spin({ on = true, px = 18 }: { on?: boolean; px?: number }) {
  return on ? <Tracer size="small" px={px} busy ink /> : null;
}

/** While a page's data loads. Next.js shows it through loading.tsx. */
export function PageLoader() {
  return (
    <PageTransition>
      <Loader size="page" />
    </PageTransition>
  );
}
