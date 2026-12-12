import Link from "next/link";
import { useId, type ComponentProps, type ReactNode } from "react";

export type ButtonVariant = "primary" | "secondary" | "ghost" | "ai";
export type ButtonSize = "md" | "sm";

/** Class string for Button v2 "Ink" (Figma 28:1873): md 36 px, sm 30 px, radius 7. */
export function buttonClass(variant: ButtonVariant = "primary", size: ButtonSize = "md", extra = ""): string {
  return ["btn", `btn-${variant}`, size === "sm" ? "btn-sm" : "", extra].filter(Boolean).join(" ");
}

/** The AI sparkle: a four-point star filled with the ai→accent gradient (tokens only). */
export function AiSparkle({ size = 16 }: { size?: number }) {
  const id = useId();
  return (
    <svg aria-hidden width={size} height={size} viewBox="0 0 16 16" className="ai-sparkle">
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" style={{ stopColor: "var(--ai-border)" }} />
          <stop offset="1" style={{ stopColor: "var(--accent-subtle)" }} />
        </linearGradient>
      </defs>
      <path
        d="M8 1.2c.4 3.1 1.9 4.6 5 5-.1 0 0 0 0 0-3.1.4-4.6 1.9-5 5-.4-3.1-1.9-4.6-5-5 3.1-.4 4.6-1.9 5-5Z"
        fill={`url(#${id})`}
      />
      <path d="M13 10.6c.15 1.2.7 1.75 1.9 1.9-1.2.15-1.75.7-1.9 1.9-.15-1.2-.7-1.75-1.9-1.9 1.2-.15 1.75-.7 1.9-1.9Z" fill={`url(#${id})`} />
    </svg>
  );
}

type Common = { variant?: ButtonVariant; size?: ButtonSize; icon?: ReactNode; children: ReactNode };

/** A real <button>. The AI variant brings its own sparkle unless an icon is given. */
export function Button({ variant = "primary", size = "md", icon, className = "", children, type = "button", ...rest }: Common & ComponentProps<"button">) {
  return (
    <button type={type} className={buttonClass(variant, size, className)} {...rest}>
      {icon ?? (variant === "ai" ? <AiSparkle size={size === "sm" ? 14 : 16} /> : null)}
      {children}
    </button>
  );
}

/** A link that looks like Button v2. */
export function ButtonLink({ variant = "primary", size = "md", icon, className = "", children, ...rest }: Common & ComponentProps<typeof Link>) {
  return (
    <Link className={buttonClass(variant, size, className)} {...rest}>
      {icon ?? (variant === "ai" ? <AiSparkle size={size === "sm" ? 14 : 16} /> : null)}
      {children}
    </Link>
  );
}
