import type { Metadata } from "next";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { SignInForm } from "@/features/auth/sign-in-form";
import { SESSION_COOKIE } from "@/lib/auth/session";

export const metadata: Metadata = { title: "Sign in" };

const API_ORIGIN = process.env.API_ORIGIN ?? "http://127.0.0.1:8010";

/** Is the visitor's session still live? Asked directly (not via apiGet, which would send a 401
 *  back here). Any failure means "no": the form shows. */
async function signedIn(): Promise<boolean> {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) return false;
  try {
    const resp = await fetch(`${API_ORIGIN}/auth/me`, {
      headers: { cookie: `${SESSION_COOKIE}=${token}`, accept: "application/json" },
      cache: "no-store",
    });
    return resp.ok;
  } catch {
    return false;
  }
}

/** Employee ID sign-in (ADR-012). Lands on the product dashboard unless a safe `next` is given.
 *  Someone already signed in goes straight on (a product card in the landing nav sends here). */
export default async function Page({ searchParams }: { searchParams: Promise<{ next?: string }> }) {
  const { next } = await searchParams;
  // Only same-site paths, never "//host" or a full URL.
  const safeNext = next && next.startsWith("/") && !next.startsWith("//") ? next : "/dashboard";
  if (await signedIn()) redirect(safeNext);
  return <SignInForm next={safeNext} />;
}
