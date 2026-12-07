import { cookies } from "next/headers";

/** Name of the httpOnly session cookie the backend identity API sets (backend/app/core/config.py). */
export const SESSION_COOKIE = "rq_session";

/** True when the visitor carries a session cookie. Server only.
 *  Presence check only, for UI (show "Docs" / "Open app"): it does not prove the session is
 *  still valid. Anything that protects data must ask the backend. */
export async function hasSessionCookie(): Promise<boolean> {
  return (await cookies()).has(SESSION_COOKIE);
}
