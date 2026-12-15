import { PageTransition } from "@/features/portal/page-transition";

const W = ["w-24", "w-14", "w-28"];

/** Skeleton while a page's data loads (Figma S3). */
export default function Loading() {
  return (
    <PageTransition>
      <div role="status" aria-label="Loading" className="flex flex-col gap-10">
        <div className="flex flex-col gap-4">
          <span className="fl-skeleton h-3 w-64" />
          <span className="fl-skeleton h-9 w-[560px] max-w-full" />
        </div>
        <div className="qi-card qi-kpis">
          {[0, 1, 2, 3].map((i) => (
            <div key={i} className="qi-kpi">
              {W.map((w) => (
                <span key={w} className={`fl-skeleton h-3 ${w}`} />
              ))}
            </div>
          ))}
        </div>
        <div className="qi-card fl-list">
          {[0, 1, 2].map((i) => (
            <div key={i} className="flex flex-col gap-3 px-7 py-6">
              <span className="fl-skeleton h-3.5 w-72" />
              <span className="fl-skeleton h-3 w-48" />
            </div>
          ))}
        </div>
      </div>
    </PageTransition>
  );
}
