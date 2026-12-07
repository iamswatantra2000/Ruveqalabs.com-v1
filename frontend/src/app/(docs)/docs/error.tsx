"use client";

import { usePathname } from "next/navigation";
import { useEffect, useSyncExternalStore } from "react";

import { DocsStatusView } from "@/features/docs/shell/status-view";

function subscribe(cb: () => void) {
  window.addEventListener("online", cb);
  window.addEventListener("offline", cb);
  return () => {
    window.removeEventListener("online", cb);
    window.removeEventListener("offline", cb);
  };
}

/** D14 offline (91:870) / page failed to load (91:1016): the docs error boundary. Offline when
 *  the browser says so, otherwise a render error. Try again re-renders the segment. */
export default function DocsError({ error, retry }: { error: unknown; retry: () => void }) {
  const path = usePathname();
  const online = useSyncExternalStore(subscribe, () => navigator.onLine, () => true);
  useEffect(() => {
    console.error(error);
  }, [error]);
  return <DocsStatusView kind={online ? "render-error" : "offline"} path={path} onRetry={retry} />;
}
