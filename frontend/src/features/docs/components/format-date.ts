/** "6 Dec 2026" (or "6 Dec" without the year) from an ISO day, in UTC so server and browser agree.
 *  Returns the input unchanged if it isn't a date. */
export function formatDate(iso: string, withYear = true): string {
  const d = new Date(`${iso.slice(0, 10)}T00:00:00Z`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: withYear ? "numeric" : undefined, timeZone: "UTC" });
}
