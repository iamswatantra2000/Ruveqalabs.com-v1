import { Loader } from "@/features/portal/loader";
import { PageTransition } from "@/features/portal/page-transition";

export default function Loading() {
  return (
    <PageTransition>
      <Loader size="page" text="Working out capability for each measurement" />
    </PageTransition>
  );
}
