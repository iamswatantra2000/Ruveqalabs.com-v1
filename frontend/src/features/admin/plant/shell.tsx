import { ChevronRight } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";

/** The header every Plant settings screen shares (Figma page "Plant settings"): where it is, one
 *  sentence, and the screen's one action on the right. Works in server and client components. */
export function SettingsHeader({ plant, href, lead, rest, children }: { plant: string; href?: string; lead: string; rest?: string; children?: ReactNode }) {
  const crumbs = [{ label: "Products", href: "/dashboard" }, { label: "Plant settings", href }];
  return (
    <header className="pt-rise flex flex-col gap-3">
      <nav aria-label="Breadcrumb">
        <ol className="flex items-center gap-1.5 type-body-sm text-fg-muted">
          {crumbs.map((c, i) => (
            <li key={c.label} className="flex items-center gap-1.5" aria-current={c.href ? undefined : "page"}>
              {i > 0 && <ChevronRight aria-hidden size={14} strokeWidth={1.75} />}
              {c.href ? (
                <Link href={c.href} transitionTypes={["nav-back"]} className="-mx-1 rounded-[6px] px-1 duration-fast hover:text-fg-primary">
                  {c.label}
                </Link>
              ) : (
                <span className="text-fg-secondary">{c.label}</span>
              )}
            </li>
          ))}
        </ol>
      </nav>
      <div className="flex items-end justify-between gap-8">
        <div className="flex min-w-0 flex-1 flex-col gap-3">
          <p className="pt-eyebrow text-fg-muted">Plant settings · {plant}</p>
          <h1 className="fl-h1 text-fg-primary">
            {lead} {rest && <span className="inline-block text-fg-muted">{rest}</span>}
          </h1>
        </div>
        {children && <div className="flex shrink-0 items-center gap-3">{children}</div>}
      </div>
    </header>
  );
}
