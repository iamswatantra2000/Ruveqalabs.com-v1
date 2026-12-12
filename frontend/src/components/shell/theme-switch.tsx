"use client";

import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";

import { THEME_COOKIE, type Theme } from "@/lib/theme";

const OPTIONS: { value: Theme; label: string; Icon: typeof Sun }[] = [
  { value: "light", label: "Light", Icon: Sun },
  { value: "dark", label: "Dark", Icon: Moon },
];

/** Sun / moon segmented switch (Figma top bar v2 28:1954). Saved for a year in a cookie. */
export function ThemeSwitch({ initial }: { initial: Theme }) {
  const [theme, setTheme] = useState<Theme>(initial);

  // The page-level side of a choice: the <html> theme now, the cookie for the next render.
  useEffect(() => {
    const root = window.document.documentElement;
    root.setAttribute("data-theme", theme);
    window.document.cookie = `${THEME_COOKIE}=${theme}; path=/; max-age=31536000; samesite=lax`;
  }, [theme]);

  return (
    <div role="radiogroup" aria-label="Theme" className="flex items-center gap-0.5 rounded-[9px] bg-sunken p-[3px]">
      {OPTIONS.map(({ value, label, Icon }) => (
        <button
          key={value}
          type="button"
          role="radio"
          aria-checked={theme === value}
          aria-label={label}
          title={`${label} theme`}
          onClick={() => setTheme(value)}
          className="flex size-[30px] items-center justify-center rounded-[7px] text-fg-muted duration-fast hover:text-fg-primary aria-checked:bg-surface aria-checked:text-fg-primary aria-checked:shadow-[0_1px_2px_var(--border-strong)]"
        >
          <Icon aria-hidden size={16} strokeWidth={1.75} />
        </button>
      ))}
    </div>
  );
}
