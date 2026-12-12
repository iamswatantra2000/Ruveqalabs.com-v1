import { Factory } from "lucide-react";

import { Logo } from "./logo";
import { SearchBox } from "./search-box";
import { SignOutButton } from "./sign-out-button";
import { ThemeSwitch } from "./theme-switch";
import type { Me } from "@/lib/api/types";
import type { Theme } from "@/lib/theme";

function initials(name: string): string {
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] ?? "") + (parts.length > 1 ? (parts.at(-1)?.[0] ?? "") : "")).toUpperCase() || "?";
}

/** "P. Sharma" from "Priya Sharma". */
function shortName(name: string): string {
  const parts = name.trim().split(/\s+/);
  return parts.length > 1 ? `${parts[0]?.[0] ?? ""}. ${parts.at(-1) ?? ""}` : name;
}

const ROLE: Record<string, string> = {
  qe: "Quality engineer",
  quality_engineer: "Quality engineer",
  quality_head: "Quality head",
  supervisor: "Supervisor",
  operator: "Operator",
  admin: "Admin",
  tenant_admin: "Admin",
};
const roleName = (r: string | undefined) => (r ? (ROLE[r] ?? r.replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase())) : null);

/** Top bar v2 (Figma 28:1954), 64 px glass: logo | plant | ⌘K search | theme | profile. */
export function TopBar({ theme, me }: { theme: Theme; me: Me }) {
  const plants = me.plants.map((p) => p.name).join(", ");
  const who = me.user.employee_id ?? me.user.email ?? me.user.display_name;
  const role = roleName(me.plants[0]?.roles[0]);
  return (
    <header className="app-glass sticky top-0 z-10 flex h-app-topbar items-center gap-6 border-b border-subtle px-7">
      <div className="flex min-w-0 shrink-0 items-center gap-5">
        <Logo />
        <span aria-hidden className="h-6 w-px bg-default" />
        <span className="flex min-w-0 items-center gap-2 type-body-sm font-medium text-fg-primary" title={me.tenant.name}>
          <Factory aria-hidden size={16} strokeWidth={1.75} className="shrink-0 text-fg-muted" />
          <span className="truncate">{plants}</span>
        </span>
      </div>
      <div className="flex min-w-0 flex-1 justify-center">
        <SearchBox />
      </div>
      <div className="flex shrink-0 items-center gap-4">
        <ThemeSwitch initial={theme} />
        <span aria-hidden className="h-6 w-px bg-default" />
        <div className="flex items-center gap-2.5" title={`${me.user.display_name} · ${who}`}>
          <span
            aria-hidden
            className="flex size-8 items-center justify-center rounded-full bg-[linear-gradient(135deg,var(--accent-bg),var(--ai-solid))] type-caption font-semibold text-fg-on-accent"
          >
            {initials(me.user.display_name)}
          </span>
          <span className="hidden flex-col leading-none xl:flex">
            <span className="type-body-sm font-semibold text-fg-primary">{shortName(me.user.display_name)}</span>
            {role && <span className="type-caption text-fg-muted">{role}</span>}
          </span>
          <span className="sr-only">Signed in as {me.user.display_name} ({who})</span>
        </div>
        <SignOutButton />
      </div>
    </header>
  );
}
