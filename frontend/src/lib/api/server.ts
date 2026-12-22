/** Server only (reads next/headers cookies). */
import { cookies } from "next/headers";
import { notFound, redirect } from "next/navigation";

import { SESSION_COOKIE } from "@/lib/auth/session";
import { ApiError, type ApiErrorBody } from "./types";
import { API_ORIGIN } from "@/lib/api/origin";
import { noAccess } from "@/features/portal/no-access";


/** GET from the FastAPI app on the server, forwarding the visitor's session cookie.
 *  A 401 (no session, or it ended) sends the visitor to sign-in, a 403 to a page that says whose
 *  job this is; other errors throw ApiError. */
export async function apiGet<T>(path: string): Promise<T> {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) redirect("/sign-in");
  const resp = await fetch(`${API_ORIGIN}${path}`, {
    headers: { cookie: `${SESSION_COOKIE}=${token}`, accept: "application/json" },
    cache: "no-store",
  });
  if (resp.status === 401) redirect("/sign-in");
  if (resp.status === 403) redirect(noAccess(path));
  if (!resp.ok) {
    const body = (await resp.json().catch(() => null)) as ApiErrorBody | null;
    throw new ApiError(resp.status, body?.error?.code ?? "error", body?.error?.message ?? `API ${resp.status}`);
  }
  return (await resp.json()) as T;
}

/** apiGet for the record a page is about: a missing one (404) or a malformed id (422) shows the
 *  not-found page instead of "we couldn't load this page". */
export async function apiGetOr404<T>(path: string): Promise<T> {
  try {
    return await apiGet<T>(path);
  } catch (err) {
    if (err instanceof ApiError && (err.status === 404 || err.status === 422)) notFound();
    throw err;
  }
}
