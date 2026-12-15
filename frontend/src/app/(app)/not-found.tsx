import Link from "next/link";

import { btn, Calm, FlowHeader } from "@/features/ncr/flow-ui";

/** A link to something that was removed, mistyped, or belongs to another plant. */
export default function NotFound() {
  return (
    <div className="flex flex-col gap-10">
      <FlowHeader eyebrow="Quality Intelligence" lead="We couldn't find that." rest="Check the link.">
        <Link href="/ncrs" transitionTypes={["nav-back"]} className={btn.primary}>
          See all NCRs
        </Link>
      </FlowHeader>
      <Calm title="It doesn't exist, or it isn't in your plants">If someone sent you this link, ask them for the NCR number and find it in the list.</Calm>
    </div>
  );
}
