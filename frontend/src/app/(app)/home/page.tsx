import { ClipboardList } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Home" };

/** Role home (QE: "My work queue"). Until the queue exists it is an empty state with one next step. */
export default function Page() {
  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <div>
        <p className="type-label text-fg-muted">My work queue</p>
        <h1 className="type-title-1">Home</h1>
      </div>
      <section className="flex flex-col items-start gap-3 rounded-card border border-subtle bg-surface p-6">
        <span className="flex size-10 items-center justify-center rounded-button bg-sunken text-fg-secondary">
          <ClipboardList aria-hidden size={20} strokeWidth={1.5} />
        </span>
        <h2 className="type-title-3">Nothing assigned to you yet</h2>
        <p className="text-fg-secondary">
          NCRs you own and 8D steps that are due will collect here. Start from the NCR list.
        </p>
        <Link
          href="/ncrs"
          className="flex h-control-md items-center rounded-button bg-accent-bg px-[14px] type-body font-semibold whitespace-nowrap text-fg-on-accent duration-fast hover:bg-accent-hover"
        >
          Open NCRs
        </Link>
      </section>
    </div>
  );
}
