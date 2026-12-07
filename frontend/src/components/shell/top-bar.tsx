import { Logo } from "./logo";
import { SignOutButton } from "./sign-out-button";
import { ThemeSwitch } from "./theme-switch";
import type { Me } from "@/lib/api/types";
import type { Theme } from "@/lib/theme";

function initials(name: string): string {
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] ?? "") + (parts.length > 1 ? (parts.at(-1)?.[0] ?? "") : "")).toUpperCase() || "?";
}

/** App top bar, 52 px: logo and plant on the left; theme, who is signed in and sign out on the
 *  right. The plant switcher and ⌘K search arrive with their slices. */
export function TopBar({ theme, me }: { theme: Theme; me: Me }) {
  const plants = me.plants.map((p) => p.name).join(", ");
  const who = me.user.employee_id ?? me.user.email ?? me.user.display_name;
  return (
    <header className="sticky top-0 z-10 flex h-topbar-h items-center justify-between border-b border-subtle bg-surface px-4">
      <div className="flex min-w-0 items-center gap-4">
        <Logo />
        <span className="truncate type-body-sm text-fg-secondary" title={me.tenant.name}>
          {plants}
        </span>
      </div>
      <div className="flex items-center gap-3">
        <ThemeSwitch initial={theme} />
        <span
          aria-label={`Signed in as ${me.user.display_name} (${who})`}
          title={`${me.user.display_name} · ${who}`}
          className="flex size-8 items-center justify-center rounded-full bg-accent-subtle type-caption font-semibold text-accent-fg"
        >
          {initials(me.user.display_name)}
        </span>
        <SignOutButton />
      </div>
    </header>
  );
}
