import Link from "next/link";

import { btn } from "@/features/ncr/flow-ui";

/** An address that leads nowhere. `back`: the nearest place that does. */
export function Lost({ back }: { back: { href: string; label: string } }) {
  return (
    <div className="mx-auto flex max-w-[560px] flex-col items-center gap-5 px-8 pt-[max(48px,18dvh)] pb-16 text-center">
      <h1 className="pt-h1 text-fg-primary">This page isn&apos;t here</h1>
      <p className="type-body text-fg-secondary">The link may be old or mistyped, or it belongs to a plant you don&apos;t work in.</p>
      <Link href={back.href} className={btn.primary}>
        {back.label}
      </Link>
    </div>
  );
}
