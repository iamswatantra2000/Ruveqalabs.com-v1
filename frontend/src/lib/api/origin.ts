/** Where the FastAPI app answers, server side. API_URL wins over the older API_ORIGIN, so the
 *  backend address can move without editing (and re-verifying) the old variable in Vercel. */
export const API_ORIGIN = process.env.API_URL ?? process.env.API_ORIGIN ?? "http://127.0.0.1:8010";
