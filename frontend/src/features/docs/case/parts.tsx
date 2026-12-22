import { CircleCheck, Info, TriangleAlert } from "lucide-react";

const PART = {
  safe: "text-strong",
  suspect: "text-accent-bg",
  returned: "text-danger-solid",
  missed: "text-warning-solid",
} as const;
export type PartKind = keyof typeof PART;

/** One bracket on the line (Figma Docs story/Bracket). Decorative: the text beside it says the same. */
export function Bracket({ kind, className = "w-5" }: { kind: PartKind; className?: string }) {
  return (
    <svg aria-hidden viewBox="0 0 20 24" fill="none" className={`${PART[kind]} ${className} shrink-0 transition-colors duration-fast`}>
      <path d="M4 3v12a5 5 0 0 0 5 5h8" stroke="currentColor" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

const TONE = {
  info: { box: "bg-accent-subtle", icon: "text-accent-fg", Icon: Info },
  success: { box: "bg-success-bg", icon: "text-success-fg", Icon: CircleCheck },
  warning: { box: "bg-warning-bg", icon: "text-warning-fg", Icon: TriangleAlert },
} as const;

/** What the reader's last action means. Read out when it changes. */
export function Result({ tone, title, children }: { tone: keyof typeof TONE; title: string; children: React.ReactNode }) {
  const { box, icon, Icon } = TONE[tone];
  return (
    <div role="status" className={`flex min-h-[76px] gap-3 rounded-xl px-5 py-4 transition-colors duration-base ${box}`}>
      <Icon aria-hidden size={16} strokeWidth={1.5} className={`mt-[3px] shrink-0 ${icon}`} />
      <div className="flex flex-col gap-0.5">
        <p className="type-docs-small-strong text-fg-primary">{title}</p>
        <p className="type-docs-small text-fg-secondary">{children}</p>
      </div>
    </div>
  );
}

export function Instruction({ children }: { children: React.ReactNode }) {
  return <p className="type-docs-small-strong text-fg-primary">{children}</p>;
}
