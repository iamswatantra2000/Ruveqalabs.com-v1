import { ArrowRight } from "lucide-react";
import Image from "next/image";

import logoDark from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-dark.svg";

import type { Tone } from "./content";

/** Small building blocks shared by the landing sections (Signal component specs, section 5). */

export function Logo({ width = 117 }: { width?: number }) {
  return <Image src={logoDark} alt="Ruveqalabs" width={width} height={Math.round((width * 150) / 676)} unoptimized />;
}

/** Glass pill with a dot and a mono label ("PLATFORM", "WHY RUVEQALABS"). */
export function SectionTag({ children }: { children: React.ReactNode }) {
  return (
    <span className="lp-glass lp-eyebrow inline-flex w-fit items-center gap-2 rounded-full px-3 py-1.5 text-fg-secondary">
      <span aria-hidden className="size-1.5 rounded-full bg-accent-bg" />
      {children}
    </span>
  );
}

const TONE: Record<Tone, string> = {
  warning: "bg-warning-bg border-warning-border text-warning-fg [--dot:var(--warning-solid)]",
  success: "bg-success-bg border-success-border text-success-fg [--dot:var(--success-solid)]",
  info: "bg-info-bg border-info-border text-info-fg [--dot:var(--info-solid)]",
  danger: "bg-danger-bg border-danger-border text-danger-fg [--dot:var(--danger-solid)]",
};

/** Status chip: always dot + word (status is never colour-only). */
export function StatusChip({ tone, children }: { tone: Tone; children: React.ReactNode }) {
  return (
    <span className={`inline-flex h-6 w-fit shrink-0 items-center gap-1.5 rounded-full border pr-2.5 pl-2 text-caption whitespace-nowrap ${TONE[tone]}`}>
      <span aria-hidden className="size-1.5 rounded-full bg-(--dot)" />
      {children}
    </span>
  );
}

/** AI chip: Iris, only on AI-made content. */
export function AiChip({ children }: { children: React.ReactNode }) {
  return (
    <span className="inline-flex h-6 w-fit shrink-0 items-center gap-1.5 rounded-full border border-ai-border bg-ai-bg pr-2.5 pl-2 text-caption whitespace-nowrap text-ai-fg">
      <span aria-hidden className="size-1.5 rounded-full bg-ai-solid" />
      {children}
    </span>
  );
}

/** Citation chip: the source of a claim. */
export function Citation({ children }: { children: React.ReactNode }) {
  return (
    <span className="inline-flex h-6 w-fit shrink-0 items-center gap-1.5 rounded-[6px] border border-default bg-sunken pr-2.5 pl-2 font-mono text-[11.5px] whitespace-nowrap text-fg-secondary">
      <span aria-hidden className="size-[5px] bg-accent-fg" />
      {children}
    </span>
  );
}

/** Confidence: three bars + a word, never a bare percentage. */
export function Confidence({ level = 3, word = "High" }: { level?: 1 | 2 | 3; word?: string }) {
  return (
    <span className="inline-flex shrink-0 items-center gap-2">
      <span aria-hidden className="flex gap-[3px]">
        {[1, 2, 3].map((i) => (
          <span key={i} className={`h-[5px] w-[14px] rounded-[2px] ${i <= level ? "bg-ai-solid" : "bg-strong"}`} />
        ))}
      </span>
      <span className="text-caption text-ai-fg">{word}</span>
    </span>
  );
}

export function Arrow({ size = 16 }: { size?: number }) {
  return <ArrowRight aria-hidden size={size} strokeWidth={2} className="lp-arrow" />;
}

/** Product-UI frame: three dots, a mono path and a status on the right. */
export function ScreenFrame({ path, status, children }: { path: string; status?: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className="lp-glass-solid flex flex-col gap-3.5 rounded-[20px] p-4 sm:p-6">
      <div className="flex flex-wrap items-center gap-2">
        <span aria-hidden className="flex gap-1.5">
          {[0, 1, 2].map((i) => (
            <span key={i} className="size-2 rounded-full bg-strong" />
          ))}
        </span>
        <span className="font-mono text-[11.5px] text-fg-muted">{path}</span>
        <span className="flex-1" />
        {status}
      </div>
      {children}
    </div>
  );
}
