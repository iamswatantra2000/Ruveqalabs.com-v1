import { ArrowRight } from "lucide-react";
import Image from "next/image";
import Link from "next/link";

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

/** Small status word on products and docs ("Pilot", "Preview", "Roadmap", "Soon"). Pilot gets
 *  the success dot; the rest are quiet, so the menu doesn't shout. Never colour-only. */
export function StatusTag({ status }: { status: "Pilot" | "Preview" | "Roadmap" | "Soon" }) {
  const tone =
    status === "Pilot"
      ? "border-success-border bg-success-bg text-success-fg"
      : status === "Preview"
        ? "border-info-border bg-info-bg text-info-fg"
        : "border-default bg-sunken text-fg-muted";
  return (
    <span className={`inline-flex h-5 shrink-0 items-center rounded-full border px-2 font-mono text-[10.5px] font-normal tracking-[0.04em] uppercase ${tone}`}>
      {status}
    </span>
  );
}

/** A link that is a Next <Link> for routes ("/docs…") and a plain <a> for anchors ("#faq"). */
export function Go({ href, ...rest }: React.ComponentProps<"a"> & { href: string }) {
  return href.startsWith("/") ? <Link href={href} {...rest} /> : <a href={href} {...rest} />;
}

/** Icon tile: a Phosphor duotone glyph in a lit glass tile with a brand-gradient rim.
 *  tone "ai" tints it Iris (AI-made things only). Sizes: sm (menus, chips), md, lg (cards). */
export function Glyph({
  icon: Icon,
  tone = "accent",
  size = "md",
}: {
  icon: import("@phosphor-icons/react").Icon;
  tone?: "accent" | "ai";
  size?: "xs" | "sm" | "md" | "ml" | "lg";
}) {
  const box = { xs: "size-8 rounded-[10px]", sm: "size-9 rounded-[11px]", md: "size-11 rounded-[13px]", ml: "size-12 rounded-[14px]", lg: "size-14 rounded-[17px]" }[size];
  const px = { xs: 16, sm: 19, md: 22, ml: 24, lg: 28 }[size];
  return (
    <span data-tone={tone} className={`lp-glyph grid shrink-0 place-items-center ${box}`}>
      <Icon aria-hidden size={px} weight="duotone" className="lp-glyph-icon" />
    </span>
  );
}

/** Status chip on the v3 suite cards (Figma "Chip · ok" / "Chip · info"): dot + mono word. */
export function SuiteChip({ status }: { status: "Pilot" | "Preview" }) {
  const tone = status === "Pilot" ? "border-success-fg bg-success-bg text-success-fg [--dot:var(--success-solid)]" : "border-accent-bg bg-accent-subtle text-accent-fg [--dot:var(--accent-fg)]";
  return (
    <span className={`inline-flex h-[26px] w-fit shrink-0 items-center gap-1.5 rounded-full border pr-2.5 pl-2 font-mono text-[11.5px] uppercase ${tone}`}>
      <span aria-hidden className="size-1.5 rounded-full bg-(--dot)" />
      {status}
    </span>
  );
}
