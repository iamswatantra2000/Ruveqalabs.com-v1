import { ApiError, type ApiErrorBody } from "./types";

const OFFLINE = "We couldn't reach Ruveqalabs. Check your connection and try again.";

/** POST a file (multipart) to the FastAPI app; same errors as apiPost. */
export async function apiUpload<T>(path: string, form: FormData): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(`/api${path}`, { method: "POST", body: form, credentials: "same-origin" });
  } catch {
    throw new ApiError(0, "offline", OFFLINE);
  }
  return readResponse<T>(resp);
}

/** POST JSON to the FastAPI app from the browser (same origin via the /api rewrite, so the
 *  httpOnly session cookie goes along). Throws ApiError with the backend's message. */
export async function apiPost<T>(path: string, body?: unknown): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(`/api${path}`, {
      method: "POST",
      headers: { "content-type": "application/json", accept: "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      credentials: "same-origin",
    });
  } catch {
    throw new ApiError(0, "offline", OFFLINE);
  }
  return readResponse<T>(resp);
}

/** PUT JSON (same errors as apiPost). */
export const apiPut = <T>(path: string, body: unknown) => sendJson<T>("PUT", path, body);

/** PATCH JSON (same errors as apiPost). */
export const apiPatch = <T>(path: string, body: unknown) => sendJson<T>("PATCH", path, body);

async function sendJson<T>(method: "PUT" | "PATCH", path: string, body: unknown): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(`/api${path}`, {
      method,
      headers: { "content-type": "application/json", accept: "application/json" },
      body: JSON.stringify(body),
      credentials: "same-origin",
    });
  } catch {
    throw new ApiError(0, "offline", OFFLINE);
  }
  return readResponse<T>(resp);
}

/** DELETE (same errors as apiPost). */
export async function apiDelete<T>(path: string): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(`/api${path}`, { method: "DELETE", headers: { accept: "application/json" }, credentials: "same-origin" });
  } catch {
    throw new ApiError(0, "offline", OFFLINE);
  }
  return readResponse<T>(resp);
}

async function readResponse<T>(resp: Response): Promise<T> {
  if (resp.status === 204) return undefined as T;
  if (resp.ok) return (await resp.json()) as T;
  const err = (await resp.json().catch(() => null)) as ApiErrorBody | null;
  const message =
    err?.error?.message ??
    (resp.status === 422 ? "Some fields don't look right. Check them and try again." : "Something went wrong on our side. Try again in a minute.");
  throw new ApiError(resp.status, err?.error?.code ?? "error", message, err?.error);
}

/** GET JSON from the FastAPI app in the browser (same errors as apiPost). For screens that
 *  refresh one piece of data in place, such as plant data health after an inline import. */
export async function apiGetClient<T>(path: string): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(`/api${path}`, { headers: { accept: "application/json" }, credentials: "same-origin", cache: "no-store" });
  } catch {
    throw new ApiError(0, "offline", OFFLINE);
  }
  return readResponse<T>(resp);
}
