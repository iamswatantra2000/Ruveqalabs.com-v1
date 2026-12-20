/** Times are stored in UTC and shown in the plant's own time zone (an IANA name such as
 *  "Europe/Berlin"), never the reader's or the server's. Every function takes the zone, so a
 *  screen can't forget it. */

const cache = new Map<string, Intl.DateTimeFormat>();

function format(iso: string | Date, tz: string, options: Intl.DateTimeFormatOptions, locale = "en-IN"): Intl.DateTimeFormatPart[] {
  const key = `${locale}|${tz}|${JSON.stringify(options)}`;
  let f = cache.get(key);
  if (!f) cache.set(key, (f = new Intl.DateTimeFormat(locale, { ...options, timeZone: tz })));
  return f.formatToParts(new Date(iso));
}
const text = (parts: Intl.DateTimeFormatPart[]) => parts.map((p) => p.value).join("");

const DAY: Intl.DateTimeFormatOptions = { day: "numeric", month: "short" };
const CLOCK: Intl.DateTimeFormatOptions = { hour: "2-digit", minute: "2-digit", hourCycle: "h23" };

export const day = (iso: string | Date, tz: string) => text(format(iso, tz, DAY));
export const date = (iso: string | Date, tz: string) => text(format(iso, tz, { ...DAY, year: "numeric" }));
export const weekday = (iso: string | Date, tz: string) => text(format(iso, tz, { ...DAY, weekday: "long" }));
export const time = (iso: string | Date, tz: string) => text(format(iso, tz, CLOCK));
export const dayTime = (iso: string | Date, tz: string) => text(format(iso, tz, { ...DAY, ...CLOCK }));
export const dateTime = (iso: string | Date, tz: string) => text(format(iso, tz, { ...DAY, year: "numeric", ...CLOCK }));

/** A calendar day with no time, "2026-11-21", as "21 November". It is the same day in every zone. */
export const dayMonth = (iso: string) => text(format(iso, "UTC", { day: "numeric", month: "long" }));

/** "20–21 Nov" or "20 Nov". */
export function dayRange(from: string, to: string, tz: string): string {
  const a = day(from, tz);
  const b = day(to, tz);
  if (a === b) return a;
  const [da, ma] = a.split(" ");
  const [db, mb] = b.split(" ");
  return ma === mb ? `${da}–${db} ${mb}` : `${a} – ${b}`;
}

/** A time as a datetime-local value ("2026-11-20T21:55") on the plant's clock. */
export function toLocal(iso: string | Date | null, tz: string): string {
  if (!iso) return "";
  const p = Object.fromEntries(
    format(iso, tz, { year: "numeric", month: "2-digit", day: "2-digit", ...CLOCK }, "en-CA").map((x) => [x.type, x.value]),
  );
  return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`;
}

/** Today's date at the plant, "2026-11-20". */
export const today = (tz: string) => toLocal(new Date(), tz).slice(0, 10);

const HOUR = 3_600_000;
const asUtc = (local: string) => Date.parse(`${local}:00Z`);

/** A datetime-local value on the plant's clock as an exact time. `end` covers its whole minute,
 *  so a part made in it is inside. On the night the clocks go back a time happens twice: a start
 *  takes the first and an end the second, so the range never leaves a part out. A time skipped
 *  when the clocks go forward reads as the same time later, like the import does. */
export function fromLocal(local: string, end: boolean, tz: string): string {
  const wall = asUtc(local);
  const offsetNear = (at: number) => asUtc(toLocal(new Date(at), tz)) - at;
  const before = wall - offsetNear(wall - 24 * HOUR);
  const after = wall - offsetNear(wall + 24 * HOUR);
  const real = [before, after].filter((t) => toLocal(new Date(t), tz) === local);
  const at = real.length ? (end ? Math.max(...real) : Math.min(...real)) : before;
  return new Date(at + (end ? 59_999 : 0)).toISOString();
}
