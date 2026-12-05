"use client";

import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";

import { THEME_COOKIE, type Theme } from "@/lib/theme";

const OPTIONS: { value: Theme; label: string; Icon: typeof Sun }[] = [
  { value: "dark", label: "Dark", Icon: Moon },
  { value: "light", label: "Light", Icon: Sun },
];

/** Dark (desk, 8D workspace) or Light (office, approvals). Saved for a year in a cookie. */
export function ThemeSwitch({ initial }: { initial: Theme }) {
  const [theme, setTheme] = useState<Theme>(initial);

  // The page-level side of a choice: the <html> theme now, the cookie for the next render.
  useEffect(() => {
    const root = window.document.documentElement;
    root.setAttribute("data-theme", theme);
    window.document.cookie = `${THEME_COOKIE}=${theme}; path=/; max-age=31536000; samesite=lax`;
  }, [theme]);

  return (
    <div role="radiogroup" aria-label="Theme" className="flex rounded-button border border-default p-0.5">
      {OPTIONS.map(({ value, label, Icon }) => (
        <button
          key={value}
          type="button"
          role="radio"
          aria-checked={theme === value}
          onClick={() => setTheme(value)}
          className="flex h-control-sm items-center gap-1 rounded-input px-2 type-caption whitespace-nowrap text-fg-secondary duration-fast hover:text-fg-primary aria-checked:bg-accent-subtle aria-checked:text-accent-fg"
        >
          <Icon aria-hidden size={16} strokeWidth={1.5} />
          {label}
        </button>
      ))}
    </div>
  );
}
