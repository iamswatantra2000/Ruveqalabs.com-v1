import type { Metadata } from "next";

import { WriteEightDPreview } from "@/features/eightd/write-8d-preview";

export const metadata: Metadata = { title: "Write 8D · preview", robots: { index: false } };

/** Design preview of step 3 Write 8D (Figma 26:1741) with sample data, until the slice ships. */
export default function Page() {
  return <WriteEightDPreview />;
}
