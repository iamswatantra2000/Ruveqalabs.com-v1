import { BookOpen, ClipboardList, Clock, FileText, Lightbulb, type LucideIcon, Route } from "lucide-react";
import Link from "next/link";

import type { AskNext, AskSource, AskTold } from "@/lib/api/types";

const ICONS: Record<AskSource["kind"], LucideIcon> = { ncr: FileText, list: ClipboardList, late: Clock, guide: BookOpen, trace: Route, general: Lightbulb };
const SHOW: Partial<Record<string, string>> = { lot_used: "Where did {} go?", history: "Show {}", tool_parts: "Which parts ran on {}?", tool_changes: "When was the tool changed at {}?", dispatch: "What was on {}?" };

function opensAt({ kind, ref }: AskSource): string {
  if (kind === "guide") return ref;
  if (kind === "trace" || kind === "general") return "";
  return kind !== "list" && ref ? `/ncrs/${ref}` : "/ncrs";
}

/** The rest of an answer about quality, and what it rests on. Its first sentence is said above it. */
export function Told({ told, busy, onPick }: { told: AskTold; busy: boolean; onPick: (n: AskNext) => void }) {
  if (!told.sources.length) return null;
  // One chip per place it opens: the list and the late list are the same page,
  // and so are two sections of one guide.
  const seen = new Set<string>();
  const sources = told.sources.filter((s) => {
    const opens = s.kind === "guide" ? s.label : opensAt(s) || s.label;
    return !seen.has(opens) && seen.add(opens);
  });
  const more = told.status === "answered" ? told.lines.slice(1) : [];
  return (
    <>
      {more.length > 0 && (
        <ul className="flex flex-col gap-2.5 type-body text-fg-secondary">
          {more.map((l, i) => (
            <li key={i} className="break-words">
              {l.text}
            </li>
          ))}
        </ul>
      )}
      <ul aria-label="Where this comes from" className="flex flex-wrap gap-2">
        {sources.map((s) => {
          const Icon = ICONS[s.kind];
          const inside = (
            <>
              <Icon aria-hidden size={14} strokeWidth={2} className="shrink-0" />
              <span className="truncate">{s.label}</span>
            </>
          );
const href = opensAt(s);
          const ask = s.kind === "trace" ? SHOW[s.ref] : undefined;
          return (
            <li key={s.id} className="min-w-0">
              {href ? (
                <Link href={href} target={s.kind === "guide" ? "_blank" : undefined} className="agent-pill">
                  {inside}
                </Link>
              ) : ask ? (
                <button type="button" disabled={busy} onClick={() => onPick({ text: ask.replace("{}", s.label), question: s.ref as AskNext["question"], value: s.label, from: null, to: null })} className="agent-pill">
                  {inside}
                </button>
              ) : (
                <span className="agent-pill" data-still>
                  {inside}
                </span>
              )}
            </li>
          );
        })}
      </ul>
      {told.left_out > 0 && <p className="type-caption text-fg-muted">{told.left_out === 1 ? "One sentence was" : `${told.left_out} sentences were`} left out because the records didn’t back {told.left_out === 1 ? "it" : "them"} up.</p>}
    </>
  );
}
