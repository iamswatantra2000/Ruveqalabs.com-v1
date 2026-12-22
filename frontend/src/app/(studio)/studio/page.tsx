import { ArrowRight } from "lucide-react";
import Link from "next/link";

import { btn } from "@/features/ncr/flow-ui";
import { StudioCrumbs } from "@/features/studio/crumbs";
import { StudioHome } from "@/features/studio/home";
import { Welcome } from "@/features/studio/welcome";
import { apiGet } from "@/lib/api/server";
import type { StudioLines } from "@/lib/api/types";

const START = [
  ["Export", "Save the process as a file from your MES."],
  ["Load", "Drop the file into Studio."],
  ["Understand", "Walk through each step in plain words."],
];

export default async function Page() {
  // If the welcome can't be asked for, the page simply opens without it.
  const [{ lines }, welcome] = await Promise.all([apiGet<StudioLines>("/studio/lines"), apiGet<{ seen: boolean }>("/studio/welcome").catch(() => ({ seen: true }))]);
  const home = <Home lines={lines} />;
  return welcome.seen ? home : <Welcome>{home}</Welcome>;
}

function Home({ lines }: StudioLines) {
  if (lines.length > 0)
    return (
      <div className="mx-auto flex max-w-[1240px] flex-col gap-[max(32px,8dvh)] px-8 pt-8 pb-16">
        <StudioCrumbs />
        <StudioHome lines={lines} />
      </div>
    );
  return (
    <div className="mx-auto flex max-w-[880px] flex-col items-start gap-12 px-8 pt-8 pb-16">
      <StudioCrumbs />
      <header className="flex flex-col gap-3">
        <h1 className="st-display text-fg-primary">See what your process really does</h1>
        <p className="st-body text-fg-secondary">Three small steps. Nothing in your MES changes.</p>
      </header>
      <ol className="grid w-full gap-6 md:grid-cols-3">
        {START.map(([title, body], i) => (
          <li key={title} className="flex flex-col gap-2 border-t-2 border-accent-bg pt-4">
            <span className="type-body-sm text-accent-fg">Step {i + 1}</span>
            <span className="st-heading text-fg-primary">{title}</span>
            <span className="type-body-sm text-fg-secondary">{body}</span>
          </li>
        ))}
      </ol>
      <Link href="/studio/load" className={btn.primary}>
        Load your first process <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
      </Link>
    </div>
  );
}
