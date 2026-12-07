import Link from "next/link";
import type { ReactNode } from "react";

/** Tiny inline-Markdown renderer for short texts outside MDX pages (glossary definitions):
 *  [links](/href), **bold**, `code`. Anything else stays plain text. Server-safe. */
const TOKEN = /\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`/g;

export function InlineMd({ text }: { text: string }) {
  const out: ReactNode[] = [];
  let last = 0;
  for (const m of text.matchAll(TOKEN)) {
    const i = m.index ?? 0;
    if (i > last) out.push(text.slice(last, i));
    if (m[1] && m[2]) {
      const href = m[2];
      out.push(
        href.startsWith("/") ? (
          <Link key={i} href={href}>
            {m[1]}
          </Link>
        ) : (
          <a key={i} href={href} rel="noreferrer">
            {m[1]}
          </a>
        ),
      );
    } else if (m[3]) out.push(<strong key={i}>{m[3]}</strong>);
    else if (m[4]) out.push(<code key={i}>{m[4]}</code>);
    last = i + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return <>{out}</>;
}
