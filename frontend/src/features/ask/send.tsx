"use client";

import { ArrowUp } from "lucide-react";
import { useSyncExternalStore } from "react";

const never = () => () => {};

/** The round send button. Off until the page can act on it: an Enter before that would reload the
 *  page and lose the question. */
export function Send({ busy = false }: { busy?: boolean }) {
  const ready = useSyncExternalStore(never, () => true, () => false);
  return (
    <button type="submit" aria-label="Ask" disabled={busy || !ready} className="chat-send">
      <ArrowUp aria-hidden size={20} strokeWidth={2.25} />
    </button>
  );
}
