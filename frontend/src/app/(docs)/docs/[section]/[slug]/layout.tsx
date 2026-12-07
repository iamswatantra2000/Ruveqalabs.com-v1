import { notFound } from "next/navigation";

import { getDocMeta } from "@/features/docs/content/loader";

/** Checks the page exists before the segment's loading boundary (./loading.tsx sits inside this
 *  layout), so an unknown /docs/<section>/<slug> answers HTTP 404, not a streamed 200. */
export default async function DocSegmentLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ section: string; slug: string }>;
}) {
  const { section, slug } = await params;
  if (!getDocMeta(section, slug)) notFound();
  return children;
}
