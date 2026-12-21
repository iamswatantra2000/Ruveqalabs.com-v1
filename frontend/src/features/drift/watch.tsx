"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

/** While a check runs: asks again every two seconds until the page has its result. */
export function Watch() {
  const router = useRouter();
  useEffect(() => {
    const timer = setInterval(() => router.refresh(), 2000);
    return () => clearInterval(timer);
  }, [router]);
  return null;
}
