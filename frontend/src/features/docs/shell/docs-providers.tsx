"use client";

import { useSearchParams } from "next/navigation";

import { ProgressPresetProvider } from "@/features/docs/progress/provider";
import { SearchProvider } from "@/features/docs/search/search-provider";

import { DensitySync } from "./density";

/** Client providers for the docs shell: floor density sync, `?state=` progress presets and the
 *  ⌘K search overlay. They read the URL, so the layout wraps them in <Suspense>. */
export function DocsProviders({ children }: { children: React.ReactNode }) {
  const search = useSearchParams().toString();
  return (
    <ProgressPresetProvider>
      <SearchProvider>
        <DensitySync search={search} />
        {children}
      </SearchProvider>
    </ProgressPresetProvider>
  );
}
