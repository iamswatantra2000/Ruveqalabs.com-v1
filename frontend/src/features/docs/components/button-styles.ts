/** Signal Button (Figma 5:159) as class strings for the docs components: height 44 (48 on floor),
 *  radius button, UI/Button type, focus ring from Signal's :focus-visible base, disabled 45 %.
 *  Plain functions, no cva: the repo has no class-variance-authority and these are three variants. */
export type ButtonVariant = "primary" | "secondary" | "ghost";

const BASE =
  "inline-flex min-h-11 items-center justify-center gap-2 rounded-button px-5 type-docs-button whitespace-nowrap " +
  "transition-[background-color,border-color,color,transform] duration-fast ease-docs-out active:scale-[0.97] " +
  "disabled:cursor-not-allowed disabled:opacity-45 disabled:active:scale-100 [[data-density=floor]_&]:min-h-docs-target";

const VARIANT: Record<ButtonVariant, string> = {
  primary: "bg-accent-bg text-fg-on-accent hover:bg-accent-hover disabled:hover:bg-accent-bg",
  secondary: "border border-strong bg-raised text-fg-primary hover:border-control",
  ghost: "text-fg-secondary hover:text-fg-primary hover:bg-raised",
};

export function buttonClass(variant: ButtonVariant = "secondary", extra = ""): string {
  return `${BASE} ${VARIANT[variant]} ${extra}`.trim();
}
