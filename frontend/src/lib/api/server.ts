/** Server only (reads next/headers cookies). */
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { SESSION_COOKIE } from "@/lib/auth/session";
import { ApiError, type ApiErrorBody } from "./types";

const API_ORIGIN = process.env.API_ORIGIN ?? "http://127.0.0.1:8010";

/** GET from the FastAPI app on the server, forwarding the visitor's session cookie.
 *  A 401 (no session, or it ended) sends the visitor to sign-in; other errors throw ApiError. */
export async function apiGet<T>(path: string): Promise<T> {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) redirect("/sign-in");
  const resp = await fetch(`${API_ORIGIN}${path}`, {
    headers: { cookie: `${SESSION_COOKIE}=${token}`, accept: "application/json" },
    cache: "no-store",
  });
  if (resp.status === 401) redirect("/sign-in");
  if (!resp.ok) {
    const body = (await resp.json().catch(() => null)) as ApiErrorBody | null;
    throw new ApiError(resp.status, body?.error?.code ?? "error", body?.error?.message ?? `API ${resp.status}`);
  }
  return (await resp.json()) as T;
}
