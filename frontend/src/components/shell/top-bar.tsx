import { Logo } from "./logo";
import { ThemeSwitch } from "./theme-switch";
import type { Theme } from "@/lib/theme";

/** App top bar, 52 px. Plant switcher, ⌘K search and the avatar menu arrive with their slices. */
export function TopBar({ theme }: { theme: Theme }) {
  return (
    <header className="sticky top-0 z-10 flex h-topbar-h items-center justify-between border-b border-subtle bg-surface px-4">
      <Logo />
      <ThemeSwitch initial={theme} />
    </header>
  );
}
