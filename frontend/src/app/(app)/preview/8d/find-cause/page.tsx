import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { FindCausePreview } from "@/features/eightd/find-cause-preview";

export const metadata: Metadata = { title: "Find cause · preview", robots: { index: false } };

/** Design preview of step 2 Find cause (Figma 25:1637) with sample data, until the slice ships. */
export default function Page() {
  // Sample data that looks real: only for us, never on a plant's app.
  if (process.env.NODE_ENV === "production") notFound();
  return <FindCausePreview />;
}
