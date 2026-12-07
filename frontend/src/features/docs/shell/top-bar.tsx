import { Sparkles } from "lucide-react";
import Image from "next/image";
import Link from "next/link";

import { SearchTrigger } from "@/features/docs/search/search-provider";

import logoDark from "../../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-dark.svg";
import logoLight from "../../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-light.svg";

import { NavDrawer } from "./nav-drawer";
import type { NavModel } from "./nav-model";

/** Docs/Top bar (Figma 67:1803), 56 px; 64 in floor density (D13: menu + logo, search field,
 *  no app actions). Visitor: Ask the docs · Open app · Sign in. Signed in (rq_session cookie):
 *  Ask the docs · Open app (secondary) · "You". Ask the docs is the Iris outline button
 *  (AI only). The logo follows the theme: dark/light files from Signal, never recoloured. */
export function DocsTopBar({ signedIn, model }: { signedIn: boolean; model: NavModel }) {
  const logo = { width: 108, height: Math.round((108 * 150) / 676) };
  return (
    <header className="sticky top-0 z-20 flex h-docs-topbar items-center justify-between gap-6 border-b border-subtle bg-canvas px-6 [[data-density=floor]_&]:px-4">
      <div className="flex w-[440px] items-center gap-3 [[data-density=floor]_&]:w-auto">
        <NavDrawer model={model} />
        <Link href="/docs" aria-label="Ruveqalabs Docs home" className="flex items-center rounded-button">
          {/* Desk follows the page theme; floor is always light (D13). */}
          <span className="contents [[data-density=floor]_&]:hidden">
            <Image src={logoDark} alt="" {...logo} priority unoptimized className="hidden dark:block" />
            <Image src={logoLight} alt="" {...logo} priority unoptimized className="block dark:hidden" />
          </span>
          <span className="hidden [[data-density=floor]_&]:contents">
            <Image src={logoLight} alt="" {...logo} unoptimized />
          </span>
        </Link>
        <span aria-hidden className="h-5 w-px bg-default" />
        <span className="type-docs-h4 text-fg-primary">Docs</span>
      </div>

      <SearchTrigger />

      <div className="flex w-[440px] items-center justify-end gap-3 [[data-density=floor]_&]:hidden">
        <Link
          href="/docs/ask"
          className="flex h-control-lg items-center gap-2 rounded-button border border-ai-border px-3 type-docs-button text-ai-fg transition-colors duration-fast hover:bg-ai-bg"
        >
          <Sparkles aria-hidden size={16} strokeWidth={1.5} />
          Ask the docs
        </Link>
        <Link
          href="/home"
          className={`flex h-control-lg items-center rounded-button px-5 type-docs-button transition-colors duration-fast ${
            signedIn ? "border border-strong bg-raised text-fg-primary hover:bg-surface" : "text-fg-secondary hover:text-fg-primary"
          }`}
        >
          Open app
        </Link>
        {signedIn ? (
          <span className="flex h-8 items-center rounded-full border border-default bg-accent-subtle px-3 type-docs-caption text-accent-fg">You</span>
        ) : (
          <Link
            href="/sign-in"
            className="flex h-control-lg items-center rounded-button border border-strong bg-raised px-5 type-docs-button text-fg-primary transition-colors duration-fast hover:bg-surface"
          >
            Sign in
          </Link>
        )}
      </div>
    </header>
  );
}
