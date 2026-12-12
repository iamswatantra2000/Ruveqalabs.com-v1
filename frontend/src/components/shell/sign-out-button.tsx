"use client";

import { LogOut } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { apiPost } from "@/lib/api/client";

/** Ends the session on the server (so it can't be reused), then goes to sign-in. */
export function SignOutButton() {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  async function signOut() {
    setBusy(true);
    try {
      await apiPost("/auth/sign-out");
    } finally {
      router.replace("/sign-in");
      router.refresh();
    }
  }
  return (
    <button
      type="button"
      onClick={signOut}
      disabled={busy}
      aria-label="Sign out"
      title="Sign out"
      className="flex size-[34px] items-center justify-center rounded-[7px] text-fg-muted duration-fast hover:bg-sunken hover:text-fg-primary disabled:opacity-45"
    >
      <LogOut aria-hidden size={16} strokeWidth={1.75} />
    </button>
  );
}
