/** The photos of one 8D section, as the reader sees them. No hooks: the report page renders it. */
import Image from "next/image";
import type { ReactNode } from "react";

import type { NcrDetail, Photo } from "@/lib/api/types";

export function PhotoGrid({ ncr, section, extra }: { ncr: NcrDetail; section: string; extra?: (p: Photo) => ReactNode }) {
  const photos = ncr.photos.filter((p) => p.section === section);
  if (!photos.length) return null;
  return (
    <ul aria-label="Photos" className="grid gap-5 sm:grid-cols-2">
      {photos.map((p) => (
        <li key={p.id} className="flex flex-col gap-2">
          {/* The API serves it only to people who can see this NCR, so Next must not cache a copy. */}
          <Image
            src={`/api/ncrs/${ncr.id}/photos/${p.id}`}
            alt={p.caption}
            width={p.width}
            height={p.height}
            unoptimized
            className="aspect-[4/3] w-full rounded-[10px] border border-subtle bg-sunken object-contain"
          />
          <span className="flex items-start justify-between gap-3 type-body-sm text-fg-secondary">
            <span className="min-w-0 break-words">{p.caption}</span>
            {extra?.(p)}
          </span>
        </li>
      ))}
    </ul>
  );
}
