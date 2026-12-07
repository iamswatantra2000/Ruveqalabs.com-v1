/** Response shapes of the FastAPI app (the schemas.py of each backend module). Keep in step by hand
 *  until the OpenAPI client is generated. */

export type Access = "do" | "view";

export type Plant = {
  id: string;
  code: string;
  name: string;
  roles: string[];
  permissions: Record<string, Access>;
};

export type Me = {
  user: { id: string; display_name: string; email: string | null; employee_id: string | null };
  tenant: { id: string; slug: string; name: string };
  plants: Plant[];
  session: { device_type: string; signed_with: string; created_at: string };
};

export type NcrStatus = "draft" | "investigating" | "contained" | "in_review" | "approved" | "closed" | (string & {});

export type Ncr = {
  id: string;
  number: string;
  title: string;
  status: NcrStatus;
  plant_id: string;
  plant_code: string;
  created_by: string;
  created_at: string;
};

export type NcrList = { items: Ncr[]; limit: number };

/** The backend's error body (backend/app/core/errors.py). */
export type ApiErrorBody = { error?: { code?: string; message?: string; request_id?: string } };

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}
