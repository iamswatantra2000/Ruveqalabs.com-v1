import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { ComponentGallery } from "@/features/docs/components/gallery";
import { Breadcrumbs } from "@/features/docs/shell/parts";

export const metadata: Metadata = { title: "Component gallery (dev)", robots: { index: false } };

/** Dev only (build-plan §11 R3): every docs component with sample content, inside the normal
 *  docs shell so `.docs-prose` and floor density apply. 404 in production builds. */
export default function ComponentGalleryPage() {
  if (process.env.NODE_ENV === "production") notFound();
  return (
    <article className="flex w-docs-content min-w-0 flex-col gap-6 [[data-density=floor]_&]:w-full">
      <Breadcrumbs items={[{ label: "Docs", href: "/docs" }, { label: "Component gallery (dev)" }]} />
      <h1 className="type-docs-h1 text-fg-primary">Component gallery</h1>
      <ComponentGallery />
    </article>
  );
}
